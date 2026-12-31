"""Contratto di configurazione: tables == required_tables == table_rules."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
CONFIGS = sorted(
    list((REPO / "datasets").glob("*/dataset.yml"))
    + list((REPO / "compose").glob("*/dataset.yml"))
)


@pytest.mark.contract
@pytest.mark.parametrize(
    "config_path", CONFIGS, ids=lambda p: f"{p.parent.parent.name}/{p.parent.name}"
)
def test_mart_tables_required_e_regole_allineati(config_path: Path) -> None:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    mart = cfg["mart"]
    declared = {t["name"] for t in mart["tables"]}
    required = set(mart.get("required_tables") or [])
    rules = set((mart.get("validate") or {}).get("table_rules") or {})
    assert declared == required, f"{config_path}: required_tables != tables"
    assert declared == rules, f"{config_path}: table_rules != tables"
