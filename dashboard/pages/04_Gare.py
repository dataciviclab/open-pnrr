"""Gare — Funnel e analisi delle gare PNRR."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sources import fmt_num, gare_procedura, kpi_gare, top_gare

st.title("📋 Gare PNRR")

# ── Funnel ────────────────────────────────────────────────────────
gare = kpi_gare()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Righe pubblicate", fmt_num(gare["n_righe"]))
k2.metric("Con CIG valido", fmt_num(gare["n_con_cig"]))
k3.metric("Gare distinte", fmt_num(gare["n_gare"]))
k4.metric("Rapporto agg./gara", f"{gare['pct_aggiudicazione']:.1f}%")

st.caption(
    "Le righe senza CIG valido (assenza per legge o CIG non valido) restano "
    "fuori dalle gare: dettaglio in `mart_assenza_cig`."
)

st.divider()

# ── Funnel chart ──────────────────────────────────────────────────
st.subheader("Funnel gare")
funnel_data = [
    ("Righe pubblicate", int(gare["n_righe"])),
    ("Con CIG valido", int(gare["n_con_cig"])),
    ("Gare distinte (CIG)", int(gare["n_gare"])),
]
fig = go.Figure(go.Funnel(
    y=[f[0] for f in funnel_data],
    x=[f[1] for f in funnel_data],
    textinfo="value+percent initial",
    marker_color="#6366f1",
))
fig.update_layout(height=350, margin={"t": 20})
st.plotly_chart(fig, width="stretch")

st.divider()

# ── Per procedura aggiudicazione ──────────────────────────────────
st.subheader("Per procedura di aggiudicazione")
proc = gare_procedura()

# Trunca nomi lunghi per il grafico
proc_chart = proc.copy()
proc_chart["procedura_short"] = proc_chart["descrizione_procedura_aggiudicazione"].apply(
    lambda x: x[:40] + "..." if len(str(x)) > 40 else x
)
# Inverti per Plotly (mostra il più alto in alto)
proc_chart = proc_chart.iloc[::-1]

col1, col2 = st.columns(2)
with col1:
    # Adatta unità al range dei dati
    max_val = proc_chart["importo_agg"].max()
    if max_val >= 1e9:
        proc_chart["importo_agg_display"] = proc_chart["importo_agg"] / 1e9
        y_col = "importo_agg_display"
        y_label = "Importo aggiudicato (mld €)"
        text_fmt = "%{y:.1f} mld €"
    else:
        proc_chart["importo_agg_display"] = proc_chart["importo_agg"] / 1e6
        y_col = "importo_agg_display"
        y_label = "Importo aggiudicato (mln €)"
        text_fmt = "%{y:.0f} mln €"

    fig = px.bar(proc_chart, x=y_col, y="procedura_short", orientation="h",
                 labels={y_col: y_label, "procedura_short": "Procedura"})
    fig.update_layout(height=max(400, len(proc_chart) * 35), yaxis_title="",
                      xaxis_title=y_label, margin={"l": 300})
    fig.update_traces(texttemplate="%{x:.1f} mld €" if "mld" in y_label else "%{x:.0f} mln €",
                      textposition="outside", textfont_size=10)
    st.plotly_chart(fig, width="stretch")

with col2:
    st.dataframe(proc.rename(columns={
        "descrizione_procedura_aggiudicazione": "Procedura",
        "n_gare": "Gare", "importo_agg": "Agg. (€)",
    }), width="stretch", hide_index=True)

st.divider()

# ── Top 20 gare per importo ──────────────────────────────────────
st.subheader("Top 20 gare per importo")
top = top_gare()

st.dataframe(
    top.rename(columns={
        "cup": "CUP", "cig": "CIG", "oggetto_principale_contratto": "Oggetto",
        "descrizione_procedura_aggiudicazione": "Procedura",
        "imp_gara": "Imp. Gara (€)", "imp_agg": "Imp. Agg. (€)",
        "data_pubblicazione_cig": "Pubblicazione", "data_aggiudicazione_definitiva": "Aggiudicazione",
    }),
    width="stretch",
    hide_index=True,
)

st.caption("Dati: Italia Domani (MEF/SoGeI) · Fonte: open-pnrr")
