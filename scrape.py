"""Ambil 5000 ulasan terbaru Gojek dari Google Play dan simpan ke data/ulasan.csv.

Hanya kolom content, score, at yang disimpan (tanpa nama pengguna).
"""
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews

APP_ID = "com.gojek.app"
JUMLAH = 5000
KELUAR = Path(__file__).parent / "data" / "ulasan.csv"


def main():
    hasil, _ = reviews(
        APP_ID, lang="id", country="id", sort=Sort.NEWEST, count=JUMLAH
    )
    df = pd.DataFrame(hasil)[["content", "score", "at"]]
    df["content"] = df["content"].astype(str).str.strip()
    df = df[df["content"] != ""].drop_duplicates(subset="content").reset_index(drop=True)
    KELUAR.parent.mkdir(exist_ok=True)
    df.to_csv(KELUAR, index=False)
    print(f"Tersimpan: {KELUAR} ({len(df)} baris)")
    print(df.head(5).to_string())


if __name__ == "__main__":
    main()
