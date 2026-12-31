"""Panoramica — Visione d'insieme del PNRR italiano."""

import plotly.express as px
import streamlit as st
from sources import (
    fmt_eur,
    fmt_num,
    kpi_gare,
    kpi_pagamenti,
    kpi_progetti,
    missioni_sintesi,
    stato_progetti,
)

st.title("📊 Panoramica PNRR")

# ── KPI principali ────────────────────────────────────────────────
kpi = kpi_progetti()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Progetti totali", fmt_num(int(kpi["n_progetti"])))
k2.metric("Fin. PNRR", fmt_eur(kpi["fin_pnrr"]))
k3.metric("In corso", fmt_num(int(kpi["in_corso"])))
k4.metric("Conclusi", fmt_num(int(kpi["conclusi"])))

st.divider()

# ── Pagamenti ─────────────────────────────────────────────────────
st.subheader("Assorbimento fondi")
pag = kpi_pagamenti()

k1, k2, k3 = st.columns(3)
k1.metric("Finanziato PNRR", fmt_eur(pag["fin_pnrr"]))
k2.metric("Pagato PNRR", fmt_eur(pag["pag_pnrr"]))
k3.metric("Tasso assorbimento", f"{pag['tasso_pct']}%",
          delta="target 67%" if pag["tasso_pct"] < 67 else "target raggiunto",
          delta_color="inverse" if pag["tasso_pct"] < 67 else "normal")

st.divider()

# ── Gare ──────────────────────────────────────────────────────────
st.subheader("Gare PNRR")
gare = kpi_gare()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Gare (CIG validi)", fmt_num(gare["n_gare"]))
k2.metric("Aggiudicate", fmt_num(gare["n_aggiudicate"]))
k3.metric("Importo gare", fmt_eur(gare["tot_gara"]))
k4.metric("Importo aggiudicato", fmt_eur(gare["tot_agg"]))
st.caption(
    "Gare = CIG validi distinti; righe senza CIG valido escluse "
    "(dettaglio in `mart_assenza_cig`)."
)

st.divider()

# ── Stato avanzamento ─────────────────────────────────────────────
st.subheader("Stato di avanzamento progetti")
stato = stato_progetti()

col1, col2 = st.columns(2)
with col1:
    fig = px.pie(stato, names="stato_avanzamento", values="n_progetti",
                 title="Per numero progetti")
    fig.update_layout(height=350)
    st.plotly_chart(fig, width="stretch")

with col2:
    fig = px.pie(stato, names="stato_avanzamento", values="fin_pnrr",
                 title="Per finanziamento PNRR")
    fig.update_layout(height=350)
    st.plotly_chart(fig, width="stretch")

st.divider()

# ── Top missioni ──────────────────────────────────────────────────
st.subheader("Top missioni per finanziamento")
miss = missioni_sintesi()[["missione", "descrizione_missione", "n_progetti", "fin_pnrr"]]

# Adatta unità al range dei dati
max_val = miss["fin_pnrr"].max()
if max_val >= 1e9:
    miss_display = miss.copy()
    miss_display["fin_pnrr_display"] = miss_display["fin_pnrr"] / 1e9
    y_col = "fin_pnrr_display"
    y_label = "Fin. PNRR (mld €)"
else:
    miss_display = miss.copy()
    miss_display["fin_pnrr_display"] = miss_display["fin_pnrr"] / 1e6
    y_col = "fin_pnrr_display"
    y_label = "Fin. PNRR (mln €)"

fig = px.bar(miss_display, x="descrizione_missione", y=y_col,
             color="missione",
             labels={y_col: y_label, "descrizione_missione": "Missione"})
fig.update_layout(height=450, xaxis_tickangle=-45, xaxis_title="", yaxis_title=y_label)
fig.update_traces(texttemplate="%{y:.1f} mld €" if "mld" in y_label else "%{y:.0f} mln €",
                  textposition="outside", textfont_size=10)
st.plotly_chart(fig, width="stretch")

st.caption("Dati: Italia Domani (MEF/SoGeI) · Fonte: open-pnrr")
