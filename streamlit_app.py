import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))

import pandas as pd
import plotly.express as px
import streamlit as st

from audit import (
    load_decisions,
    acceptance_rates_by_group,
    disparity_report,
    ethical_risk_score,
    generate_recommendations,
    model_quality_report,
    SENSITIVE_COLUMNS,
)

st.set_page_config(page_title="Audit IA des algorithmes publics", layout="wide")

st.title("🏛️ Audit IA des algorithmes publics")
st.caption("Projet éducatif open source — données fictives, audit de biais, transparence et recours.")

uploaded = st.sidebar.file_uploader("Importer un CSV de décisions", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded)
else:
    df = load_decisions(str(ROOT / "data" / "decisions_publiques_fictives.csv"))

st.sidebar.markdown("### Paramètres")
selected_dimension = st.sidebar.selectbox("Dimension à analyser", SENSITIVE_COLUMNS)

risk = ethical_risk_score(df)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Score de risque", f"{risk['score_sur_100']} / 100")
col2.metric("Niveau", risk["niveau"])
col3.metric("Écart max acceptation", risk["ecart_max_acceptation"])
col4.metric("Taux de recours", risk["taux_recours_global"])

st.subheader("Données analysées")
st.dataframe(df, use_container_width=True)

st.subheader(f"Taux d'acceptation par groupe : {selected_dimension}")
rates = acceptance_rates_by_group(df, selected_dimension)
st.dataframe(rates, use_container_width=True)
fig = px.bar(
    rates,
    x=selected_dimension,
    y="taux_acceptation_algo",
    text="taux_acceptation_algo",
    title="Taux d'acceptation algorithmique par groupe",
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Rapport de disparités")
disp = disparity_report(df)
st.dataframe(disp, use_container_width=True)

st.subheader("Qualité approximative par rapport à la décision humaine")
quality = model_quality_report(df)
st.json(quality)

st.subheader("Recommandations éthiques")
for rec in generate_recommendations(df):
    st.write("- " + rec)

st.warning(
    "Ce démonstrateur ne prouve pas qu'un algorithme est juste ou injuste. "
    "Un vrai audit exige des données complètes, une analyse juridique, une consultation des personnes concernées "
    "et une évaluation sociotechnique indépendante."
)
