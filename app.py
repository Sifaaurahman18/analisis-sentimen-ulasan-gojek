from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from teks import top_ngram

DATA = Path(__file__).parent / "data" / "hasil_sentimen.csv"
WARNA = {"negative": "#d62728", "neutral": "#7f7f7f", "positive": "#2ca02c"}

st.set_page_config(page_title="Sentimen Ulasan Gojek", layout="wide")
st.title("Analisis Sentimen Ulasan Aplikasi Gojek")


@st.cache_data
def muat(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["at"] = pd.to_datetime(df["at"])
    return df


if not DATA.exists():
    st.error(f"File `{DATA.relative_to(DATA.parent.parent)}` belum ada.")
    st.info(
        "Langkah: jalankan `python scrape.py` -> upload `data/ulasan.csv` ke "
        "`sentimen_colab.ipynb` di Google Colab -> unduh `hasil_sentimen.csv` -> "
        "simpan ke folder `data/` lalu muat ulang halaman ini."
    )
    st.stop()

df = muat(DATA)
tmin, tmax = df["at"].dt.date.min(), df["at"].dt.date.max()
rentang = st.sidebar.date_input("Rentang tanggal", (tmin, tmax), min_value=tmin, max_value=tmax)
if len(rentang) != 2:
    st.warning("Pilih tanggal awal dan akhir.")
    st.stop()
d = df[(df["at"].dt.date >= rentang[0]) & (df["at"].dt.date <= rentang[1])]
if d.empty:
    st.warning("Tidak ada ulasan pada rentang tanggal ini.")
    st.stop()

st.metric("Jumlah ulasan", f"{len(d):,}")

kiri, kanan = st.columns(2)
dist = d["sentimen"].value_counts().reset_index()
dist.columns = ["sentimen", "jumlah"]
kiri.subheader("Distribusi sentimen")
kiri.plotly_chart(
    px.bar(dist, x="sentimen", y="jumlah", color="sentimen", color_discrete_map=WARNA),
    width='stretch',
)

kanan.subheader("Tren per waktu")
rentang_hari = (rentang[1] - rentang[0]).days
frek = "D" if rentang_hari <= 60 else "W"
tren = d.groupby([pd.Grouper(key="at", freq=frek), "sentimen"]).size().reset_index(name="jumlah")
kanan.plotly_chart(
    px.line(tren, x="at", y="jumlah", color="sentimen", color_discrete_map=WARNA),
    width='stretch',
)

st.subheader("Keluhan terbanyak (ulasan negatif)")
neg = d.loc[d["sentimen"] == "negative", "content"]
if neg.empty:
    st.write("Tidak ada ulasan negatif pada rentang ini.")
else:
    a, b = st.columns(2)
    for kol, (judul, lo, hi) in zip((a, b), (("Kata", 1, 1), ("Frasa", 2, 3))):
        t = top_ngram(neg, lo, hi)
        kol.markdown(f"**{judul}**")
        kol.plotly_chart(
            px.bar(t[::-1], x="jumlah", y="istilah", orientation="h"),
            width='stretch',
        )

st.subheader("Contoh ulasan")
pilih = st.selectbox("Sentimen", ["semua"] + sorted(d["sentimen"].unique()))
contoh = d if pilih == "semua" else d[d["sentimen"] == pilih]
st.dataframe(
    contoh.sample(min(10, len(contoh)), random_state=None)[["at", "score", "sentimen", "content"]],
    width='stretch',
    hide_index=True,
)
