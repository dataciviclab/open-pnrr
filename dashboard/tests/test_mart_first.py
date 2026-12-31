"""Policy MART-first della dashboard Open PNRR.

Le pagine 01–05 leggono solo MART; la Scheda CUP (lookup record-level) e la
pagina SQL restano le uniche eccezioni dichiarate.
"""

from __future__ import annotations

from pathlib import Path

import pytest

DASHBOARD = Path(__file__).resolve().parent.parent

RECORD_LEVEL_PAGES = {"06_Scheda_CUP.py"}
SQL_PAGES = {"07_SQL.py"}
FORBIDDEN = (
    "query_progetti",
    "query_gare",
    "query_pagamenti",
    "query_clean",
    "_query_clean",
    "FROM clean_input",
)


@pytest.mark.policy
def test_pagine_01_05_non_leggono_clean() -> None:
    for page in sorted((DASHBOARD / "pages").glob("*.py")):
        if page.name in RECORD_LEVEL_PAGES | SQL_PAGES:
            continue
        text = page.read_text(encoding="utf-8")
        for marker in FORBIDDEN:
            assert marker not in text, f"{page.name}: usa {marker}"


@pytest.mark.policy
def test_query_clean_solo_nella_scheda_cup() -> None:
    pages_with_query = {
        page.name
        for page in (DASHBOARD / "pages").glob("*.py")
        if "query_progetti(" in page.read_text(encoding="utf-8")
        or "query_gare(" in page.read_text(encoding="utf-8")
        or "query_pagamenti(" in page.read_text(encoding="utf-8")
    }
    assert pages_with_query == RECORD_LEVEL_PAGES
