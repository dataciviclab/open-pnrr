"""Test semantici dei mart PNRR su fixture DuckDB.

Proteggono i contratti e le regressioni emerse nella revisione standard mart:
- `n_progetti` = righe clean (CUP + codice_locale_progetto), non CUP distinti;
- `mart_composizione_fonte` include PNRR e ricostruisce `pagamento_totale`;
- `mart_sintesi` pagamenti conta solo CUP con pagamento > 0;
- gare: un CIG ripetuto su più righe CUP conta una volta; le righe senza CIG
  valido stanno fuori dalle gare e in `mart_assenza_cig`;
- indicatori target: niente percentuali ponderate tra unità di misura diverse;
  la percentuale valida sta in `mart_per_indicatore` (una unità per indicatore).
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
AVANZAMENTO = REPO_ROOT / "datasets" / "pnrr-avanzamento-indicatori" / "sql"
INDICATORI_TARGET = REPO_ROOT / "datasets" / "pnrr-indicatori-target" / "sql"
TAG = REPO_ROOT / "datasets" / "pnrr-tag-clima-digitale" / "sql"
QUADRO = REPO_ROOT / "datasets" / "pnrr-quadro-finanziario" / "sql"


def run_mart(sql_path: Path, columns: list[str], values: str) -> list[dict[str, Any]]:
    con = duckdb.connect()
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel = con.execute(sql_path.read_text(encoding="utf-8"))
        names = [desc[0] for desc in rel.description]
        return [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()


GARE_COLUMNS = [
    "data_pubblicazione_cig", "importo_complessivo_gara", "importo_aggiudicazione",
    "cig", "cup", "cig_stato", "data_aggiudicazione_definitiva",
]


@pytest.mark.contract
def test_mart_serie_anno_gare_deduplica_cig_ed_esclude_senza_cig_valido() -> None:
    rows = run_mart(
        GARE / "mart_serie_anno.sql",
        columns=GARE_COLUMNS,
        values=(
            "(DATE '2024-03-01',1000,800,'CIG1','CUP1','valido',DATE '2024-04-01'),"
            "(DATE '2024-03-01',1000,800,'CIG1','CUP2','valido',DATE '2024-04-01'),"
            "(DATE '2024-09-01',500,200,'CIG2','CUP2','valido',DATE '2024-09-15'),"
            "(DATE '2023-01-01',400,100,NULL,'CUP3','assente',CAST(NULL AS DATE)),"
            "(DATE '2024-10-01',999,999,NULL,'CUP4','non_valido',CAST(NULL AS DATE)),"
            "(CAST(NULL AS DATE),2000,2000,'CIG3','CUP5','valido',CAST(NULL AS DATE))"
        ),
    )
    by_anno = {row["anno"]: row for row in rows}
    assert set(by_anno) == {2024}
    assert by_anno[2024]["n_gare"] == 2
    assert by_anno[2024]["n_cup"] == 2
    assert by_anno[2024]["tot_importo_complessivo"] == 1500
    assert by_anno[2024]["tot_importo_aggiudicazione"] == 1000
    assert by_anno[2024]["pct_aggiudicazione"] == pytest.approx(66.67)


@pytest.mark.contract
def test_mart_sintesi_gare_deduplica_cig_e_conta_assenza_a_parte() -> None:
    rows = run_mart(
        GARE / "mart_sintesi.sql",
        columns=GARE_COLUMNS,
        values=(
            "(DATE '2024-03-01',1000,800,'CIG1','CUP1','valido',DATE '2024-04-01'),"
            "(DATE '2024-03-01',1000,800,'CIG1','CUP2','valido',DATE '2024-04-01'),"
            "(DATE '2024-01-01',500,100,'CIG2','CUP2','valido',DATE '2024-02-01'),"
            "(DATE '2023-01-01',200,0,NULL,'CUP3','assente',CAST(NULL AS DATE)),"
            "(CAST(NULL AS DATE),1000,1000,NULL,'CUP4','non_valido',CAST(NULL AS DATE))"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_gare"] == 2
    assert row["n_cup"] == 2
    assert row["tot_importo_complessivo"] == 1500
    assert row["tot_importo_aggiudicazione"] == 900
    assert row["pct_aggiudicazione"] == pytest.approx(60.0)
    assert str(row["min_data_pubblicazione"]) == "2024-01-01"
    assert str(row["max_data_pubblicazione"]) == "2024-03-01"
    assert row["n_righe_clean"] == 5
    assert row["n_righe_con_cig"] == 3
    assert row["n_righe_senza_cig"] == 1
    assert row["n_righe_cig_non_valido"] == 1
    assert row["n_aggiudicate"] == 2


@pytest.mark.contract
def test_mart_submisura_deduplica_cig_dentro_la_submisura() -> None:
    rows = run_mart(
        GARE / "mart_submisura.sql",
        columns=[
            "codice_univoco_submisura", "descrizione_submisura", "cig", "cup",
            "cig_stato", "importo_complessivo_gara", "importo_aggiudicazione",
            "data_aggiudicazione_definitiva",
        ],
        values=(
            "('SUB1','Sub 1','CIG1','CUP1','valido',1000,800,DATE '2024-01-01'),"
            "('SUB1','Sub 1','CIG1','CUP2','valido',1000,800,DATE '2024-01-01'),"
            "('SUB1','Sub 1','CIG2','CUP2','valido',500,0,NULL),"
            "('SUB2','Sub 2',NULL,'CUP3','assente',300,100,NULL)"
        ),
    )
    by_sub = {row["codice_univoco_submisura"]: row for row in rows}
    assert by_sub["SUB1"]["n_gare"] == 2
    assert by_sub["SUB1"]["n_cup"] == 2
    assert by_sub["SUB1"]["tot_importo_complessivo"] == 1500
    assert by_sub["SUB1"]["tot_importo_aggiudicazione"] == 800
    assert by_sub["SUB1"]["media_importo_aggiudicazione"] == pytest.approx(400.0)
    assert by_sub["SUB1"]["n_aggiudicate"] == 1
    assert by_sub["SUB2"]["n_gare"] == 0
    assert by_sub["SUB2"]["tot_importo_complessivo"] == 0


@pytest.mark.contract
def test_mart_procedura_deduplica_cig_e_non_conta_senza_cig() -> None:
    rows = run_mart(
        GARE / "mart_procedura.sql",
        columns=[
            "descrizione_procedura_aggiudicazione", "cig",
            "importo_aggiudicazione", "data_aggiudicazione_definitiva", "cig_stato",
        ],
        values=(
            "('PROC A','CIG1',800,DATE '2024-01-01','valido'),"
            "('PROC A','CIG1',800,DATE '2024-01-01','valido'),"
            "('PROC A','CIG2',0,NULL,'valido'),"
            "(CAST(NULL AS VARCHAR),'CIG3',100,DATE '2024-01-01','valido'),"
            "(CAST(NULL AS VARCHAR),NULL,50,NULL,'assente')"
        ),
    )
    by_proc = {row["descrizione_procedura_aggiudicazione"]: row for row in rows}
    assert by_proc["PROC A"]["n_gare"] == 2
    assert by_proc["PROC A"]["tot_importo_aggiudicazione"] == 800
    assert by_proc["PROC A"]["media_importo_aggiudicazione"] == pytest.approx(400.0)
    assert by_proc["PROC A"]["n_aggiudicate"] == 1
    assert by_proc["NON DICHIARATA"]["n_gare"] == 1
    assert by_proc["NON DICHIARATA"]["tot_importo_aggiudicazione"] == 100


@pytest.mark.contract
def test_mart_assenza_cig_separa_stato_e_motivo() -> None:
    rows = run_mart(
        GARE / "mart_assenza_cig.sql",
        columns=[
            "cig", "cig_stato", "codice_motivo_assenza_cig",
            "descrizione_motivo_assenza_cig", "cup",
            "importo_complessivo_gara", "importo_aggiudicazione",
        ],
        values=(
            "(NULL,'assente','25','Mancato recupero','CUP1',100,50),"
            "(NULL,'assente','25','Mancato recupero','CUP2',200,0),"
            "(NULL,'non_valido','0',NULL,'CUP3',300,100),"
            "('CIG1','valido','0',NULL,'CUP4',999,999)"
        ),
    )
    by_key = {(row["cig_stato"], row["codice_motivo_assenza_cig"]): row for row in rows}
    assert set(by_key) == {("assente", "25"), ("non_valido", "0")}
    assente = by_key[("assente", "25")]
    assert assente["n_righe"] == 2
    assert assente["n_cup"] == 2
    assert assente["tot_importo_complessivo"] == 300
    assert assente["tot_importo_aggiudicazione"] == 50
    non_valido = by_key[("non_valido", "0")]
    assert non_valido["n_righe"] == 1
    assert non_valido["tot_importo_complessivo"] == 300


@pytest.mark.contract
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


@pytest.mark.contract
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


@pytest.mark.contract
def test_mart_missione_conta_progetti_non_cup() -> None:
    rows = run_mart(
        PROGETTI / "mart_missione.sql",
        columns=[
            "missione", "descrizione_missione", "componente", "descrizione_componente",
            "cup", "fin_pnrr", "fin_totale", "soggetto_attuatore", "cup_codice_settore",
            "stato_avanzamento",
        ],
        values=(
            "('M1','Desc','M1C1','Comp','CUP1',100,150,'SA1','01','In Corso'),"
            "('M1','Desc','M1C1','Comp','CUP1',50,80,'SA2','02','Concluso')"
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
    assert row["n_conclusi"] == 1


@pytest.mark.contract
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


@pytest.mark.contract
def test_mart_composizione_fase_iter_quota_e_fase_mancante() -> None:
    rows = run_mart(
        PROGETTI / "mart_composizione_fase_iter.sql",
        columns=["descrizione_fase_iter", "cup", "fin_pnrr", "fin_totale"],
        values=(
            "('ESECUZIONE','CUP1',100,150),"
            "('ESECUZIONE','CUP2',50,80),"
            "('','CUP3',25,25),"
            "('Fase non disponibile','CUP4',25,25),"
            "(CAST(NULL AS VARCHAR),'CUP5',25,25)"
        ),
    )
    by_fase = {row["fase_iter"]: row for row in rows}
    assert set(by_fase) == {"ESECUZIONE", "NON DISPONIBILE"}
    assert by_fase["ESECUZIONE"]["n_progetti"] == 2
    assert by_fase["ESECUZIONE"]["n_cup"] == 2
    assert by_fase["ESECUZIONE"]["quota_pct"] == pytest.approx(40.0)
    assert by_fase["NON DISPONIBILE"]["n_progetti"] == 3
    assert by_fase["NON DISPONIBILE"]["tot_fin_pnrr"] == 75
    assert sum(row["quota_pct"] for row in rows) == pytest.approx(100.0)


@pytest.mark.contract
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


@pytest.mark.contract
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


INDICATORI_COLUMNS = [
    "codice_univoco_submisura", "descrizione_submisura",
    "descrizione_indicatore", "unita_misura", "descrizione_unita_misura",
    "codice_indicatore", "cup", "valore_realizzato", "valore_programmato",
]


@pytest.mark.contract
def test_mart_per_submisura_conteggi_e_target_senza_ponderazione_mista() -> None:
    """Niente SUM/pct fra indicatori con unità diverse; unità %/km escluse dalla quota."""
    rows = run_mart(
        INDICATORI_TARGET / "mart_per_submisura.sql",
        columns=INDICATORI_COLUMNS,
        values=(
            "('SUB1','Sub','Ind 1','12.0','Numero','I1','CUP1',100,100),"
            "('SUB1','Sub','Ind 2','12.0','Numero','I2','CUP2',0,1000),"
            "('SUB1','Sub','Ind 3','27.0','Giorni','I3','CUP3',50,0),"
            "('SUB1','Sub','Ind 4','13.0','%','I4','CUP4',100,100),"
            "('SUB1','Sub','Ind 5','24.0','Metri cubi/KM/gg','I5','CUP5',50,100)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["n_righe"] == 5
    assert row["n_indicatori"] == 5
    assert row["n_cup"] == 5
    assert row["n_indicatori_valutabili"] == 2
    assert row["n_indicatori_target_raggiunto"] == 1
    assert row["quota_indicatori_target_raggiunto_pct"] == pytest.approx(50.0)
    assert "pct_realizzazione" not in row
    assert "tot_valore_realizzato" not in row
    assert "tot_valore_programmato" not in row


@pytest.mark.contract
def test_mart_per_indicatore_pct_ponderata_e_unita() -> None:
    rows = run_mart(
        INDICATORI_TARGET / "mart_per_indicatore.sql",
        columns=INDICATORI_COLUMNS,
        values=(
            "('SUB1','Sub','Ind 1','12.0','Numero','I1','CUP1',100,100),"
            "('SUB1','Sub','Ind 1','12.0','Numero','I1','CUP2',0,1000),"
            "('SUB1','Sub','Ind 2','27.0','Giorni','I2','CUP3',50,0),"
            "('SUB1','Sub','Ind 3','13.0','%','I3','CUP4',100,100),"
            "('SUB1','Sub','Ind 4','24.0','Metri cubi/KM/gg','I4','CUP5',50,100)"
        ),
    )
    by_ind = {row["codice_indicatore"]: row for row in rows}
    assert set(by_ind) == {"I1", "I2", "I3", "I4"}
    i1 = by_ind["I1"]
    assert i1["unita_misura"] == "12.0"
    assert i1["n_righe"] == 2
    assert i1["n_cup"] == 2
    assert i1["tot_valore_realizzato"] == 100
    assert i1["tot_valore_programmato"] == 1100
    assert i1["pct_realizzazione"] == pytest.approx(9.09)
    assert i1["target_raggiunto"] is False
    i2 = by_ind["I2"]
    assert i2["pct_realizzazione"] is None
    assert i2["target_raggiunto"] is None
    # unità % e per-chilometro: non valutabili anche con programmato > 0
    for code in ("I3", "I4"):
        assert by_ind[code]["pct_realizzazione"] is None
        assert by_ind[code]["target_raggiunto"] is None


@pytest.mark.contract
def test_mart_per_submisura_aggrega_descrizioni_multiple_per_codice() -> None:
    """Stesso codice con descrizioni diverse: una riga, conteggi sommati, MAX descrizione."""
    rows = run_mart(
        AVANZAMENTO / "mart_per_submisura.sql",
        columns=[
            "codice_univoco_submisura",
            "descrizione_submisura",
            "codice_indicatore",
            "valore_indicatore",
            "valore_non_disponibile",
        ],
        values=(
            "('SUB1','Descrizione B','IND1',1.0,'No'),"
            "('SUB1','Descrizione A','IND1',0.0,'No'),"
            "('SUB1','Descrizione B','IND2',NULL,'Sì'),"
            "('SUB2','Unica','IND1',2.0,'No')"
        ),
    )
    by_sub = {row["codice_univoco_submisura"]: row for row in rows}
    assert len(rows) == 2
    assert by_sub["SUB1"]["descrizione_submisura"] == "Descrizione B"
    assert by_sub["SUB1"]["n_osservazioni"] == 3
    assert by_sub["SUB1"]["n_indicatori"] == 2
    assert by_sub["SUB1"]["n_con_valore"] == 1
    assert by_sub["SUB1"]["n_non_disponibile"] == 1
    assert by_sub["SUB2"]["n_osservazioni"] == 1


@pytest.mark.contract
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


@pytest.mark.contract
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
