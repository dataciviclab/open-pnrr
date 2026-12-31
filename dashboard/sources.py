"""Fonti dati per la dashboard PNRR Intelligence.

MART-first: le pagine 01–05 leggono dai MART pubblicati. Solo la Scheda CUP
record-level (06) usa ancora query sul clean, in attesa della lookup unica.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st
from lab_connectors.duckdb.queries import (
    load_mart_table as _load_mart_table,
)
from lab_connectors.duckdb.queries import (
    query_clean as _query_clean,
)
from lab_connectors.formatters import fmt_eur as _fmt_eur
from lab_connectors.formatters import fmt_num, fmt_pct  # noqa: F401  # re-export for pages

try:
    from lab_connectors.duckdb.queries import detect_local_root
except ImportError:
    detect_local_root = None  # type: ignore[assignment]

ROOT = Path(__file__).parent.parent
PREFIX = "open-pnrr/"
YEARS = [2026]
LOCAL_ROOT = detect_local_root(repo_root=ROOT) if detect_local_root else None


def _kwargs() -> dict:
    kwargs = {"prefix": PREFIX}
    if LOCAL_ROOT:
        kwargs["local_root"] = LOCAL_ROOT
    return kwargs


@st.cache_data(ttl=3600, show_spinner=False)
def load_mart(slug: str, table: str, year: int = 2026):
    return _load_mart_table(slug, table, year, **_kwargs())


def _q(slug: str, sql: str, year: int = 2026):
    return _query_clean(slug, sql, [year], **_kwargs())


# -- Pagine 01–05: MART ------------------------------------------------------


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_progetti() -> dict:
    sintesi = load_mart("pnrr_progetti", "mart_sintesi").iloc[0]
    stato = load_mart("pnrr_progetti", "mart_stato_avanzamento")
    return {
        "n_progetti": int(sintesi["n_progetti"]),
        "fin_pnrr": float(sintesi["tot_fin_pnrr"]),
        "fin_totale": float(sintesi["tot_fin_totale"]),
        "conclusi": int(
            stato.loc[stato["stato_avanzamento"].eq("Concluso"), "n_progetti"].sum()
        ),
        "in_corso": int(
            stato.loc[stato["stato_avanzamento"].eq("In Corso"), "n_progetti"].sum()
        ),
    }


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_pagamenti() -> dict:
    sintesi = load_mart("pnrr_pagamenti", "mart_sintesi").iloc[0]
    return {
        "fin_pnrr": float(sintesi["tot_finanziamento_pnrr"]),
        "pag_pnrr": float(sintesi["tot_pagamenti_pnrr"]),
        "tasso_pct": round(float(sintesi["tasso_assorbimento_pnrr_pct"]), 1),
        "n_progetti": int(sintesi["n_progetti_con_pagamenti"]),
    }


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_gare() -> dict:
    sintesi = load_mart("pnrr_gare", "mart_sintesi").iloc[0]
    return {
        "n_righe": int(sintesi["n_righe_clean"]),
        "n_con_cig": int(sintesi["n_righe_con_cig"]),
        "n_senza_cig": int(sintesi["n_righe_senza_cig"]),
        "n_non_valido": int(sintesi["n_righe_cig_non_valido"]),
        "n_gare": int(sintesi["n_gare"]),
        "n_cup": int(sintesi["n_cup"]),
        "n_aggiudicate": int(sintesi["n_aggiudicate"]),
        "tot_gara": float(sintesi["tot_importo_complessivo"]),
        "tot_agg": float(sintesi["tot_importo_aggiudicazione"]),
        "pct_aggiudicazione": float(sintesi["pct_aggiudicazione"]),
    }


@st.cache_data(ttl=3600, show_spinner=False)
def stato_progetti() -> pd.DataFrame:
    df = load_mart("pnrr_progetti", "mart_stato_avanzamento")
    return (
        df.rename(columns={"tot_fin_pnrr": "fin_pnrr"})[
            ["stato_avanzamento", "n_progetti", "fin_pnrr"]
        ]
        .sort_values("fin_pnrr", ascending=False)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def missioni_sintesi() -> pd.DataFrame:
    df = load_mart("pnrr_progetti", "mart_missione_sintesi")
    return (
        df.rename(
            columns={
                "tot_fin_pnrr": "fin_pnrr",
                "tot_fin_totale": "fin_totale",
                "n_soggetti_attuatori": "n_soggetti",
            }
        )[
            [
                "missione",
                "descrizione_missione",
                "n_progetti",
                "fin_pnrr",
                "fin_totale",
                "n_soggetti",
            ]
        ]
        .sort_values("fin_pnrr", ascending=False)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def componenti_missione(missione: str) -> pd.DataFrame:
    df = load_mart("pnrr_progetti", "mart_missione")
    return (
        df[df["descrizione_missione"] == missione]
        .rename(
            columns={
                "tot_fin_pnrr": "fin_pnrr",
                "tot_fin_totale": "fin_totale",
                "n_soggetti_attuatori": "n_soggetti",
                "n_conclusi": "conclusi",
            }
        )[
            [
                "componente",
                "descrizione_componente",
                "n_progetti",
                "fin_pnrr",
                "fin_totale",
                "n_soggetti",
                "conclusi",
            ]
        ]
        .sort_values("fin_pnrr", ascending=False)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def stato_missione(missione: str) -> pd.DataFrame:
    df = load_mart("pnrr_progetti", "mart_stato_missione")
    return (
        df[df["descrizione_missione"] == missione]
        .rename(columns={"tot_fin_pnrr": "fin_pnrr"})[
            ["stato_avanzamento", "n_progetti", "fin_pnrr"]
        ]
        .sort_values("fin_pnrr", ascending=False)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def scadenze_progetti() -> pd.DataFrame:
    df = load_mart("pnrr_progetti", "mart_scadenze")
    out = df[
        [
            "cup",
            "titolo_progetto",
            "missione",
            "descrizione_missione",
            "stato_avanzamento",
            "data_fine_prevista",
            "data_fine_effettiva",
            "fin_pnrr",
            "fin_totale",
            "soggetto_attuatore",
        ]
    ].copy()
    out["data_fine_prevista"] = pd.to_datetime(out["data_fine_prevista"])
    out["data_fine_effettiva"] = pd.to_datetime(out["data_fine_effettiva"])
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def gare_procedura() -> pd.DataFrame:
    df = load_mart("pnrr_gare", "mart_procedura")
    out = (
        df[df["n_gare"] >= 10]
        .rename(columns={"tot_importo_aggiudicazione": "importo_agg"})[
            ["descrizione_procedura_aggiudicazione", "n_gare", "importo_agg"]
        ]
        .sort_values("importo_agg", ascending=False)
        .head(10)
    )
    return out.reset_index(drop=True)


@st.cache_data(ttl=3600, show_spinner=False)
def top_gare() -> pd.DataFrame:
    df = load_mart("pnrr_gare", "mart_top_gare")
    out = df.rename(
        columns={
            "importo_complessivo_gara": "imp_gara",
            "importo_aggiudicazione": "imp_agg",
        }
    )
    out["imp_gara"] = out["imp_gara"].round(0)
    out["imp_agg"] = out["imp_agg"].round(0)
    return (
        out[
            [
                "cup",
                "cig",
                "oggetto_principale_contratto",
                "descrizione_procedura_aggiudicazione",
                "imp_gara",
                "imp_agg",
                "data_pubblicazione_cig",
                "data_aggiudicazione_definitiva",
            ]
        ]
        .sort_values("imp_agg", ascending=False)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def pagamenti_submisura() -> pd.DataFrame:
    df = load_mart("pnrr_pagamenti", "mart_submisura")
    out = (
        df[df["tot_finanziamento_pnrr"] > 0]
        .rename(
            columns={
                "tot_finanziamento_pnrr": "fin_pnrr",
                "tot_pagamenti_pnrr": "pag_pnrr",
                "tasso_assorbimento_pnrr_pct": "tasso_pct",
            }
        )
        .copy()
    )
    out["tasso_pct"] = out["tasso_pct"].round(1)
    return (
        out[
            [
                "codice_univoco_submisura",
                "descrizione_submisura",
                "n_progetti",
                "fin_pnrr",
                "pag_pnrr",
                "tasso_pct",
            ]
        ]
        .sort_values("fin_pnrr", ascending=False)
        .head(15)
        .reset_index(drop=True)
    )


@st.cache_data(ttl=3600, show_spinner=False)
def pagamenti_dettaglio(submisura: str) -> pd.DataFrame:
    df = load_mart("pnrr_pagamenti", "mart_pagamenti_cup")
    out = df[
        (df["descrizione_submisura"] == submisura)
        & (df["finanziamento_pnrr"] > 0)
    ].copy()
    out["tasso_pct"] = (
        out["pagamento_pnrr"] / out["finanziamento_pnrr"] * 100
    ).round(1)
    return (
        out[["cup", "finanziamento_pnrr", "pagamento_pnrr", "tasso_pct"]]
        .sort_values("pagamento_pnrr", ascending=False)
        .reset_index(drop=True)
    )


# -- Scheda CUP: lookup record-level (in attesa di lookup unica) -------------


@st.cache_data(ttl=3600, show_spinner=False)
def query_progetti(sql: str, year: int = 2026):
    """Query su pnrr_progetti (clean layer), solo per la Scheda CUP."""
    return _q("pnrr_progetti", sql, year)


@st.cache_data(ttl=3600, show_spinner=False)
def query_gare(sql: str, year: int = 2026):
    """Query su pnrr_gare (clean layer), solo per la Scheda CUP."""
    return _q("pnrr_gare", sql, year)


@st.cache_data(ttl=3600, show_spinner=False)
def query_pagamenti(sql: str, year: int = 2026):
    """Query su pnrr_pagamenti (clean layer), solo per la Scheda CUP."""
    return _q("pnrr_pagamenti", sql, year)


def fmt_eur(val: float | int | None) -> str:
    """Formatta importi in euro con abbreviazione: € 4,1 mld, € 571 mln."""
    return _fmt_eur(val, compact=True)
