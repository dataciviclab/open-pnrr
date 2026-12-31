"""Contratti dei MART aggiunti per la dashboard (scadenze, top gare, missioni)."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO = Path(__file__).resolve().parents[1]
GARE = REPO / "datasets" / "pnrr-gare" / "sql"
PROGETTI = REPO / "datasets" / "pnrr-progetti" / "sql"

pytestmark = pytest.mark.contract


def run_mart(sql_path: Path, columns: list[str], values: str) -> list[dict]:
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel = con.execute(sql_path.read_text(encoding="utf-8"))
        names = [d[0] for d in rel.description]
        return [dict(zip(names, row, strict=True)) for row in rel.fetchall()]
    finally:
        con.close()


def test_mart_top_gare_dedup_cig_valido_e_rank() -> None:
    columns = [
        "cup", "cig", "oggetto_principale_contratto",
        "descrizione_procedura_aggiudicazione", "importo_complessivo_gara",
        "importo_aggiudicazione", "data_pubblicazione_cig",
        "data_aggiudicazione_definitiva", "cig_stato", "codice_interno_pda",
    ]
    rows = run_mart(
        GARE / "mart_top_gare.sql",
        columns,
        (
            "('CUP1','CIG1','O1','PROC',1000,800,DATE '2024-01-01',DATE '2024-04-01','valido','1'),"
            "('CUP2','CIG1','O1','PROC',900,700,DATE '2024-01-01',DATE '2024-04-01','valido','2'),"
            "('CUP3','CIG2','O2','PROC',500,950,DATE '2024-01-01',DATE '2024-05-01','valido','1'),"
            "('CUP4',NULL,'O3','PROC',1000,1000,DATE '2024-01-01',DATE '2024-04-01','non_valido','1')"
        ),
    )
    assert [r["cig"] for r in rows] == ["CIG2", "CIG1"]
    assert rows[0]["rank"] == 1
    assert rows[0]["importo_aggiudicazione"] == 950
    assert rows[1]["cup"] == "CUP1"
    assert rows[1]["importo_aggiudicazione"] == 800


def test_mart_missione_sintesi_e_stato_missione() -> None:
    columns = [
        "missione", "descrizione_missione", "stato_avanzamento",
        "cup", "fin_pnrr", "fin_totale", "soggetto_attuatore",
    ]
    sintesi = run_mart(
        PROGETTI / "mart_missione_sintesi.sql",
        columns,
        (
            "('M1','Digitalizzazione','In Corso','CUP1',100,150,'SA1'),"
            "('M1','Digitalizzazione','Concluso','CUP1',50,80,'SA2'),"
            "('M2','Verde','Concluso','CUP2',20,30,'SA1')"
        ),
    )
    by_m = {r["missione"]: r for r in sintesi}
    assert by_m["M1"]["n_progetti"] == 2
    assert by_m["M1"]["n_cup"] == 1
    assert by_m["M1"]["n_soggetti_attuatori"] == 2
    assert by_m["M1"]["tot_fin_pnrr"] == 150

    stato = run_mart(
        PROGETTI / "mart_stato_missione.sql",
        columns,
        (
            "('M1','Digitalizzazione','In Corso','CUP1',100,150,'SA1'),"
            "('M1','Digitalizzazione','Concluso','CUP1',50,80,'SA2')"
        ),
    )
    by_s = {r["stato_avanzamento"]: r for r in stato}
    assert by_s["In Corso"]["n_progetti"] == 1
    assert by_s["Concluso"]["tot_fin_pnrr"] == 50


def test_mart_scadenze_esclude_senza_data_e_arrotonda() -> None:
    columns = [
        "cup", "codice_locale_progetto", "codice_procedura_attivazione",
        "titolo_progetto", "missione", "descrizione_missione",
        "stato_avanzamento", "data_fine_prevista", "data_fine_effettiva",
        "fin_pnrr", "fin_totale", "soggetto_attuatore",
    ]
    rows = run_mart(
        PROGETTI / "mart_scadenze.sql",
        columns,
        (
            "('CUP1','CLP1','P1','T1','M1','Desc','In Corso',DATE '2026-12-31',NULL,100.6,120.4,'SA1'),"
            "('CUP2','CLP2','P2','T2','M1','Desc','In Corso',NULL,NULL,50.0,60.0,'SA2')"
        ),
    )
    assert len(rows) == 1
    assert rows[0]["cup"] == "CUP1"
    assert rows[0]["fin_pnrr"] == pytest.approx(101.0)
    assert rows[0]["fin_totale"] == pytest.approx(120.0)
