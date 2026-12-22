"""Buat grafik PNG untuk README dari data/hasil_sentimen.csv ke folder gambar/.

Grafik hanya berisi angka agregat, tanpa teks ulasan asli.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from teks import label_bintang, top_ngram

AKAR = Path(__file__).parent
DATA = AKAR / "data" / "hasil_sentimen.csv"
KELUAR = AKAR / "gambar"
URUT = ["negative", "neutral", "positive"]
NAMA = {"negative": "Negatif", "neutral": "Netral", "positive": "Positif"}
WARNA = {"negative": "#d62728", "neutral": "#7f7f7f", "positive": "#2ca02c"}

plt.rcParams.update({
    "figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
})


def simpan(fig, nama):
    fig.tight_layout()
    fig.savefig(KELUAR / nama, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Tersimpan:", KELUAR / nama)


def distribusi(df):
    n = df["sentimen"].value_counts().reindex(URUT, fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    bar = ax.bar([NAMA[s] for s in URUT], n.values, color=[WARNA[s] for s in URUT])
    for b, v in zip(bar, n.values):
        ax.annotate(f"{v:,}\n({v / n.sum():.1%})", (b.get_x() + b.get_width() / 2, v),
                    ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, n.max() * 1.22)
    ax.set_ylabel("Jumlah ulasan")
    ax.set_title(f"Distribusi sentimen ({n.sum():,} ulasan)")
    simpan(fig, "distribusi_sentimen.png")


def tren(df):
    t = (df.groupby([pd.Grouper(key="at", freq="W-MON", label="left", closed="left"), "sentimen"])
         .size().unstack(fill_value=0).reindex(columns=URUT, fill_value=0))
    persen = t.div(t.sum(axis=1), axis=0) * 100
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.stackplot(persen.index, [persen[s] for s in URUT],
                 labels=[NAMA[s] for s in URUT], colors=[WARNA[s] for s in URUT], alpha=0.85)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% ulasan per minggu")
    ax.set_title("Komposisi sentimen per minggu")
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1), frameon=False)
    fig.autofmt_xdate()
    simpan(fig, "tren_mingguan.png")


def matriks(df):
    bintang = df["score"].map(label_bintang)
    cm = pd.crosstab(bintang, df["sentimen"]).reindex(index=URUT, columns=URUT, fill_value=0)
    akurasi = (bintang == df["sentimen"]).mean()
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    im = ax.imshow(cm.values, cmap="Blues")
    for i in range(3):
        for j in range(3):
            v = cm.values[i, j]
            ax.text(j, i, f"{v:,}", ha="center", va="center",
                    color="white" if v > cm.values.max() / 2 else "black")
    ax.set_xticks(range(3), [NAMA[s] for s in URUT])
    ax.set_yticks(range(3), [NAMA[s] for s in URUT])
    ax.set_xlabel("Prediksi model")
    ax.set_ylabel("Label dari rating bintang")
    ax.set_title(f"Model vs rating bintang (kecocokan {akurasi:.1%})")
    fig.colorbar(im, ax=ax, fraction=0.046)
    simpan(fig, "confusion_matrix.png")


def keluhan(df):
    neg = df.loc[df["sentimen"] == "negative", "content"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, (judul, lo, hi) in zip(axes, (("Kata", 1, 1), ("Frasa (2-3 kata)", 2, 3))):
        t = top_ngram(neg, lo, hi)[::-1]
        ax.barh(t["istilah"], t["jumlah"], color=WARNA["negative"])
        ax.set_title(f"{judul} terbanyak di ulasan negatif")
        ax.set_xlabel("Jumlah kemunculan")
    simpan(fig, "keluhan_teratas.png")


def main():
    if not DATA.exists():
        raise SystemExit(f"{DATA} belum ada. Jalankan notebook Colab dulu.")
    df = pd.read_csv(DATA, parse_dates=["at"])
    KELUAR.mkdir(exist_ok=True)
    distribusi(df)
    tren(df)
    matriks(df)
    keluhan(df)


if __name__ == "__main__":
    main()
