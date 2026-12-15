from pathlib import Path

import pandas as pd
import streamlit as st

DADOS = Path(__file__).parent / "data" / "processed" / "focos.csv.gz"

st.set_page_config(page_title="Queimadas no Brasil", page_icon="🔥", layout="wide")
st.title("🔥 Queimadas no Brasil")


@st.cache_data(ttl=3600)
def carregar(modificado: float) -> pd.DataFrame:
    return pd.read_csv(DADOS, parse_dates=["data"])


if not DADOS.exists():
    st.info("Ainda não há dados. Rode o workflow 'Coleta diária' no GitHub.")
    st.stop()

df = carregar(DADOS.stat().st_mtime)
st.caption(f"Fonte: INPE, Programa Queimadas. Dados até {df['data'].max():%d/%m/%Y}.")

estados = st.sidebar.multiselect("Estado", sorted(df["estado"].dropna().unique()))
biomas = st.sidebar.multiselect("Bioma", sorted(df["bioma"].unique()))
if estados:
    df = df[df["estado"].isin(estados)]
if biomas:
    df = df[df["bioma"].isin(biomas)]
if df.empty:
    st.warning("Nenhum foco com esses filtros.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Detecções", f"{len(df):,}".replace(",", "."))
b.metric("Municípios atingidos", df[["estado", "municipio"]].drop_duplicates().shape[0])
c.metric("Mediana de dias sem chuva", f"{df['numero_dias_sem_chuva'].median():.0f}")

st.subheader("Detecções por dia")
st.line_chart(df.groupby("data").size().rename("detecções"))

esq, dir_ = st.columns(2)
esq.subheader("Por estado")
esq.bar_chart(df["estado"].value_counts().head(10), horizontal=True)
dir_.subheader("Por bioma")
dir_.bar_chart(df["bioma"].value_counts(), horizontal=True)

st.subheader("Mapa (amostra de até 5.000 pontos)")
st.map(df.sample(min(len(df), 5000), random_state=1), latitude="lat", longitude="lon", size=2000)
