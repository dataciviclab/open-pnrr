"""Regressioni clean pnrr_gare: formati numerici misti e date refuso."""

from __future__ import annotations

from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "pnrr-gare" / "sql" / "clean.sql"


def test_clean_gare_parsa_formati_misti_e_date_impossibili() -> None:
    con = duckdb.connect()
    try:
        con.execute(
            "CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')"
        )
        con.execute(
            "CREATE OR REPLACE MACRO normalize_italian_number(val) AS "
            "TRY_CAST(REPLACE(REPLACE(val::VARCHAR, '.', ''), ',', '.') AS DOUBLE)"
        )
        columns = [
            "Codice Univoco Submisura", "Descrizione Submisura",
            "Descrizione Procedura di Aggiudicazione", "CUP",
            "Codice Locale Progetto", "CIG", "CIG Accordo Quadro",
            "Codice Procedura Utente", "Modalità di Realizzazione",
            "Codice Interno PDA", "Oggetto Principale del Contratto",
            "Oggetto Gara", "Data Pubblicazione del CIG",
            "Codice Motivo Assenza CIG", "Descrizione Motivo Assenza CIG",
            "Importo Complessivo Gara", "Importo Aggiudicazione",
            "Data Aggiudicazione Definitiva", "Data di Estrazione",
        ]
        con.execute(f"CREATE TABLE raw_input ({', '.join(chr(34)+c+chr(34)+' VARCHAR' for c in columns)})")
        values = [
            (
                "M1C1.1", "Sub", "PROC", "CUP1", "CLP1", None, None, None, None, None, None, None,
                "10/04/2024", None, None,
                "3250000000.00", "3250000000.00", "11/04/2024", "16/11/2026",
            ),
            (
                "M1C1.1", "Sub", "PROC", "CUP2", "CLP2", None, None, None, None, None, None, None,
                "10/04/0202", None, None,
                "1.234,56", "499,42", "31/12/1969", "16/11/2026",
            ),
            (
                "M1C1.1", "Sub", "PROC", "CUP3", "CLP3", None, None, None, None, None, None, None,
                "10/04/2024", None, None,
                "999999", "0", None, "16/11/2026",
            ),
        ]
        placeholders = ",".join("?" for _ in columns)
        con.executemany(f"INSERT INTO raw_input VALUES ({placeholders})", values)
        sql = CLEAN_SQL.read_text().replace("{year}", "2026")
        rel = con.execute(sql)
        names = [desc[0] for desc in rel.description]
        rows = {row[names.index("cup")]: dict(zip(names, row)) for row in rel.fetchall()}
    finally:
        con.close()

    assert rows["CUP1"]["importo_complessivo_gara"] == 3_250_000_000.0
    assert rows["CUP1"]["importo_aggiudicazione"] == 3_250_000_000.0
    assert str(rows["CUP1"]["data_pubblicazione_cig"])[:10] == "2024-04-10"
    assert rows["CUP2"]["importo_complessivo_gara"] == 1234.56
    assert rows["CUP2"]["importo_aggiudicazione"] == 499.42
    # anno refuso nella fonte e data epoch → NULL
    assert rows["CUP2"]["data_pubblicazione_cig"] is None
    assert rows["CUP2"]["data_aggiudicazione_definitiva"] is None
    assert rows["CUP3"]["importo_complessivo_gara"] == 999999
    assert rows["CUP3"]["importo_aggiudicazione"] == 0
