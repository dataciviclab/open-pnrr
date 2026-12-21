"""Test semantici dei mart PNRR su fixture DuckDB.

Proteggono i contratti e le regressioni emerse nella revisione standard mart:
- `n_progetti` = righe clean (CUP + codice_locale_progetto), non CUP distinti;
- `mart_composizione_fonte` include PNRR e ricostruisce `pagamento_totale`;
- `mart_sintesi` pagamenti conta solo CUP con pagamento > 0;
- serie annuale gare esclude le date NULL (che restano nel totale di sintesi).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
GARE = REPO_ROOT / "datasets" / "pnrr-gare" / "sql"
PAGAMENTI = REPO_ROOT / "datasets" / "pnrr-pagamenti" / "sql"
PROGETTI = REPO_ROOT / "datasets" / "pnrr-progetti" / "sql"


def run_mart(sql_path: Path, columns: list[str], values: str) -> list[dict[str, Any]]:
    con = duckdb.connect()
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel = con.execute(sql_path.read_text())
        names = [desc[0] for desc in rel.description]
        return [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()


def test_mart_serie_anno_gare_esclude_date_null_e_conta_distinti() -> None:
    rows = run_mart(
        GARE / "mart_serie_anno.sql",
        columns=["data_pubblicazione_cig", "importo_complessivo_gara", "importo_aggiudicazione", "cig", "cup"],
        values=(
            "(DATE '2024-03-01',1000,800,'CIG1','CUP1'),"
            "(DATE '2024-06-01',500,200,'CIG2','CUP2'),"
            "(DATE '2024-09-01',200,0,'CIG1','CUP1'),"
            "(DATE '2023-01-01',400,100,NULL,'CUP3'),"
            "(CAST(NULL AS DATE),999,999,'CIGX','CUPX')"
        ),
    )
    by_anno = {row["anno"]: row for row in rows}
    assert set(by_anno) == {2023, 2024}
    assert by_anno[2024]["n_gare"] == 3
    assert by_anno[2024]["n_cig"] == 2
    assert by_anno[2024]["n_cup"] == 2
    assert by_anno[2024]["tot_importo_complessivo"] == 1700
    assert by_anno[2024]["tot_importo_aggiudicazione"] == 1000
    assert by_anno[2024]["pct_aggiudicazione"] == pytest.approx(58.82)
    assert by_anno[2023]["n_gare"] == 1
    assert by_anno[2023]["n_cig"] == 0


def test_mart_sintesi_gare_include_date_null() -> None:
    rows = run_mart(
        GARE / "mart_sintesi.sql",
        columns=["data_pubblicazione_cig", "importo_complessivo_gara", "importo_aggiudicazione", "cig", "cup"],
        values=(
            "(DATE '2024-03-01',1000,800,'CIG1','CUP1'),"
            "(CAST(NULL AS DATE),500,100,'CIG2','CUP2'),"
            "(DATE '2023-01-01',200,0,'CIG1','CUP1')"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_gare"] == 3
    assert row["n_cig"] == 2
    assert row["n_cup"] == 2
    assert row["tot_importo_complessivo"] == 1700
    assert row["tot_importo_aggiudicazione"] == 900
    assert row["pct_aggiudicazione"] == pytest.approx(52.94)
    assert str(row["min_data_pubblicazione"]) == "2023-01-01"
    assert str(row["max_data_pubblicazione"]) == "2024-03-01"


def test_mart_composizione_fonte_pagamenti_include_pnrr() -> None:
    columns = [
        "pagamento_pnrr", "pagamento_stato", "pagamento_stato_bilancio",
        "pagamento_stato_foi", "pagamento_fpop", "pagamento_ue",
        "pagamento_regione", "pagamento_provincia", "pagamento_comune",
        "pagamento_altro_pubblico", "pagamento_privato", "pagamento_da_reperire",
        "pagamento_pnc", "pagamento_altri_fondi", "pagamento_totale",
    ]
    rows = run_mart(
        PAGAMENTI / "mart_composizione_fonte.sql",
        columns=columns,
        values=(
            "(60,20,0,0,0,10,0,0,0,0,10,0,0,0,100),"
            "(100,0,0,0,0,0,0,0,0,0,0,0,0,0,100)"
        ),
    )
    by_fonte = {row["fonte"]: row for row in rows}
    assert len(by_fonte) == 14
    assert by_fonte["PNRR"]["importo_eur"] == 160
    assert by_fonte["PNRR"]["quota_pct"] == pytest.approx(80.0)
    assert by_fonte["Stato"]["importo_eur"] == 20
    assert by_fonte["UE (non PNRR)"]["importo_eur"] == 10
    assert by_fonte["Privato"]["importo_eur"] == 10
    assert sum(row["importo_eur"] for row in rows) == 200
    assert sum(row["quota_pct"] for row in rows) == pytest.approx(100.0)


def test_mart_sintesi_pagamenti_conta_solo_cup_con_pagamenti() -> None:
    rows = run_mart(
        PAGAMENTI / "mart_sintesi.sql",
        columns=["cup", "finanziamento_totale", "finanziamento_pnrr", "pagamento_totale", "pagamento_pnrr"],
        values=(
            "('CUP1',1000,800,400,300),"
            "('CUP1',500,400,100,50),"
            "('CUP2',1000,800,0,0)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_progetti_con_pagamenti"] == 1
    assert row["tot_pagamenti"] == 500
    assert row["tot_pagamenti_pnrr"] == 350
    # pagamento_pnrr 350 / finanziamento_pnrr (800+400+800=2000) = 17.5%
    assert row["tasso_assorbimento_pnrr_pct"] == pytest.approx(17.5)


def test_mart_missione_conta_progetti_non_cup() -> None:
    rows = run_mart(
        PROGETTI / "mart_missione.sql",
        columns=[
            "missione", "descrizione_missione", "componente", "descrizione_componente",
            "cup", "fin_pnrr", "fin_totale", "soggetto_attuatore", "cup_codice_settore",
        ],
        values=(
            "('M1','Desc','M1C1','Comp','CUP1',100,150,'SA1','01'),"
            "('M1','Desc','M1C1','Comp','CUP1',50,80,'SA2','02')"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_progetti"] == 2
    assert row["n_cup"] == 1
    assert row["tot_fin_pnrr"] == 150
    assert row["tot_fin_totale"] == 230
    assert row["media_fin_totale"] == pytest.approx(115.0)
    assert row["n_soggetti_attuatori"] == 2
    assert row["n_settori"] == 2


def test_mart_stato_avanzamento_conta_progetti_non_cup() -> None:
    rows = run_mart(
        PROGETTI / "mart_stato_avanzamento.sql",
        columns=["stato_avanzamento", "cup", "fin_pnrr", "fin_totale"],
        values=(
            "('In Corso','CUP1',100,150),"
            "('In Corso','CUP1',50,80),"
            "('Concluso','CUP2',50,20)"
        ),
    )
    by_stato = {row["stato_avanzamento"]: row for row in rows}
    assert by_stato["In Corso"]["n_progetti"] == 2
    assert by_stato["In Corso"]["n_cup"] == 1
    assert by_stato["In Corso"]["tot_fin_pnrr"] == 150
    assert by_stato["In Corso"]["pct_fin_pnrr"] == pytest.approx(75.0)
    assert by_stato["Concluso"]["n_progetti"] == 1
    assert by_stato["Concluso"]["pct_fin_pnrr"] == pytest.approx(25.0)


def test_mart_composizione_fase_iter_quota_e_fase_mancante() -> None:
    rows = run_mart(
        PROGETTI / "mart_composizione_fase_iter.sql",
        columns=["descrizione_fase_iter", "cup", "fin_pnrr", "fin_totale"],
        values=(
            "('ESECUZIONE','CUP1',100,150),"
            "('ESECUZIONE','CUP2',50,80),"
            "('','CUP3',25,25),"
            "(CAST(NULL AS VARCHAR),'CUP1',25,25)"
        ),
    )
    by_fase = {row["fase_iter"]: row for row in rows}
    assert set(by_fase) == {"ESECUZIONE", "NON DISPONIBILE"}
    assert by_fase["ESECUZIONE"]["n_progetti"] == 2
    assert by_fase["ESECUZIONE"]["n_cup"] == 2
    assert by_fase["ESECUZIONE"]["quota_pct"] == pytest.approx(50.0)
    assert by_fase["NON DISPONIBILE"]["n_progetti"] == 2
    assert by_fase["NON DISPONIBILE"]["tot_fin_pnrr"] == 50
    assert sum(row["quota_pct"] for row in rows) == pytest.approx(100.0)


def test_mart_sintesi_progetti() -> None:
    rows = run_mart(
        PROGETTI / "mart_sintesi.sql",
        columns=["cup", "fin_pnrr", "fin_totale"],
        values=(
            "('CUP1',100,150),"
            "('CUP1',50,80),"
            "('CUP2',25,25)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_progetti"] == 3
    assert row["n_cup"] == 2
    assert row["tot_fin_pnrr"] == 175
    assert row["tot_fin_totale"] == 255


AVANZAMENTO = REPO_ROOT / "datasets" / "pnrr-avanzamento-indicatori" / "sql"
INDICATORI_TARGET = REPO_ROOT / "datasets" / "pnrr-indicatori-target" / "sql"
TAG = REPO_ROOT / "datasets" / "pnrr-tag-clima-digitale" / "sql"
QUADRO = REPO_ROOT / "datasets" / "pnrr-quadro-finanziario" / "sql"


@pytest.mark.parametrize(
    "sql_path",
    [AVANZAMENTO / "mart_per_missione.sql", AVANZAMENTO / "mart_per_submisura.sql"],
    ids=["missione", "submisura"],
)
def test_mart_avanzamento_non_disponibile_case_insensitive(sql_path: Path) -> None:
    """`valore_non_disponibile` è 'sì' minuscolo nella fonte: va contato."""
    rows = run_mart(
        sql_path,
        columns=[
            "missione", "descrizione_missione", "codice_univoco_submisura",
            "descrizione_submisura", "codice_indicatore", "valore_indicatore",
            "valore_non_disponibile",
        ],
        values=(
            "('M1','Missione','SUB1','Sub','IND1',1,'sì'),"
            "('M1','Missione','SUB1','Sub','IND1',0,'No'),"
            "('M1','Missione','SUB1','Sub','IND2',2,'Sì')"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_osservazioni"] == 3
    assert row["n_indicatori"] == 2
    assert row["n_con_valore"] == 2
    assert row["n_non_disponibile"] == 2
    assert row["pct_realizzazione"] == pytest.approx(66.67)


def test_mart_per_submisura_indicatori_target_pct_ponderata() -> None:
    """La quota sui totali non è la media non pesata dei rapporti per riga."""
    rows = run_mart(
        INDICATORI_TARGET / "mart_per_submisura.sql",
        columns=[
            "codice_univoco_submisura", "descrizione_submisura",
            "codice_indicatore", "cup", "valore_realizzato", "valore_programmato",
        ],
        values=(
            "('SUB1','Sub','I1','CUP1',100,100),"
            "('SUB1','Sub','I2','CUP2',0,1000)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_righe"] == 2
    assert row["n_indicatori"] == 2
    assert row["n_cup"] == 2
    assert row["tot_valore_realizzato"] == 100
    assert row["tot_valore_programmato"] == 1100
    # media non pesata dei rapporti: (100% + 0%) / 2 = 50%
    assert row["pct_realizzazione_medio"] == pytest.approx(50.0)
    # rapporto ponderato sui totali: 100 / 1100 = 9.09%
    assert row["pct_realizzazione"] == pytest.approx(9.09)


def test_mart_sintesi_tag_clima_digitale_conta_submisure_distinte() -> None:
    """Due righe della stessa submisura: n_submisure=1, n_righe=2, somme su righe."""
    rows = run_mart(
        TAG / "mart_sintesi.sql",
        columns=[
            "codice_univoco_submisura", "importo_campo_intervento",
            "importo_clima", "importo_digitale",
        ],
        values=(
            "('SUB1',100,50,20),"
            "('SUB1',300,100,80)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_submisure"] == 1
    assert row["n_righe"] == 2
    assert row["tot_importo"] == 400
    assert row["tot_clima"] == 150
    assert row["tot_digitale"] == 100
    assert row["pct_clima"] == pytest.approx(37.5)
    assert row["pct_digitale"] == pytest.approx(25.0)


def test_mart_per_missione_quadro_finanziario() -> None:
    rows = run_mart(
        QUADRO / "mart_per_missione.sql",
        columns=["missione", "descrizione_missione", "importo_totale"],
        values=(
            "('M1','Digitalizzazione',100),"
            "('M1','Digitalizzazione',50),"
            "('M2','Rivoluzione verde',200)"
        ),
    )
    by_m = {row["missione"]: row for row in rows}
    assert by_m["M1"]["n_submisure"] == 2
    assert float(by_m["M1"]["importo_totale"]) == pytest.approx(150.0)
    assert float(by_m["M2"]["importo_totale"]) == pytest.approx(200.0)
