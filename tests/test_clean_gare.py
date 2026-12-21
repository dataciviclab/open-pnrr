"""Regressioni clean pnrr_gare: formati numerici misti, date refuso e CIG."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "pnrr-gare" / "sql" / "clean.sql"
_toolkit_spec = importlib.util.find_spec("toolkit")
assert _toolkit_spec is not None and _toolkit_spec.origin is not None
MACROS = Path(_toolkit_spec.origin).parent / "sql" / "macros.sql"


@pytest.mark.regression
def test_clean_gare_parsa_formati_misti_date_impossibili_e_cig_corrotti() -> None:
    """Regressione PR #28: importi misti, date refuso e CIG scientifici."""
    con = duckdb.connect()
    try:
        con.execute(MACROS.read_text(encoding="utf-8"))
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
                "M1C1.1", "Sub", "PROC", "CUP1", "CLP1", "A011B237AE", None, None, None, None, None, None,
                "10/04/2024", "0", None,
                "3250000000.00", "3250000000.00", "11/04/2024", "16/11/2026",
            ),
            (
                "M1C1.1", "Sub", "PROC", "CUP2", "CLP2", None, None, None, None, None, None, None,
                "10/04/0202", "25", "TEMPORANEO MANCATO RECUPERO DEL CIG DA ANAC",
                "1.234,56", "499,42", "31/12/1969", "16/11/2026",
            ),
            (
                "M1C1.1", "Sub", "PROC", "CUP3", "CLP3", "9,17E+12", None, None, None, None, None, None,
                "10/04/2024", "0", None,
                "999999", "0", None, "16/11/2026",
            ),
        ]
        placeholders = ",".join("?" for _ in columns)
        con.executemany(f"INSERT INTO raw_input VALUES ({placeholders})", values)
        sql = CLEAN_SQL.read_text(encoding="utf-8").replace("{year}", "2026")
        rel = con.execute(sql)
        names = [desc[0] for desc in rel.description]
        rows = {row[names.index("cup")]: dict(zip(names, row)) for row in rel.fetchall()}
    finally:
        con.close()

    assert rows["CUP1"]["importo_complessivo_gara"] == 3_250_000_000.0
    assert rows["CUP1"]["importo_aggiudicazione"] == 3_250_000_000.0
    assert str(rows["CUP1"]["data_pubblicazione_cig"])[:10] == "2024-04-10"
    assert rows["CUP1"]["cig"] == "A011B237AE"
    assert rows["CUP1"]["cig_stato"] == "valido"
    assert rows["CUP2"]["importo_complessivo_gara"] == 1234.56
    assert rows["CUP2"]["importo_aggiudicazione"] == 499.42
    # anno refuso nella fonte e data epoch → NULL; assenza CIG per legge
    assert rows["CUP2"]["data_pubblicazione_cig"] is None
    assert rows["CUP2"]["data_aggiudicazione_definitiva"] is None
    assert rows["CUP2"]["cig"] is None
    assert rows["CUP2"]["cig_stato"] == "assente"
    # CIG in notazione scientifica: non recuperabile → NULL ma tracciato
    assert rows["CUP3"]["cig"] is None
    assert rows["CUP3"]["cig_stato"] == "non_valido"
    assert rows["CUP3"]["importo_complessivo_gara"] == 999999
    assert rows["CUP3"]["importo_aggiudicazione"] == 0
