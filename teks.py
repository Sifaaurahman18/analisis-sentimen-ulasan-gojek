"""Fungsi teks yang dipakai bersama oleh app.py dan buat_grafik.py."""
import re
from collections import Counter

import pandas as pd

STOP = set(
    """yang dan di ke dari untuk dengan ini itu saya aku gue gw nya ga gak nggak tidak tdk ya yg
    aja saja sih deh dong udah sudah juga jadi karena kalau kalo pas atau ada akan mau lagi banget
    sekali bisa bgt tp tapi sama kok pun lah pake pakai dah mah buat dg dgn sy si bukan belum masih
    lebih sangat apa kenapa gimana gitu kayak seperti dulu jd klo trs terus aplikasi gojek""".split()
)


def top_ngram(teks, n_min, n_max, k=15):
    """Hitung n-gram terbanyak (tanpa stopword) dari kumpulan teks."""
    c = Counter()
    for t in teks:
        kata = [w for w in re.findall(r"[a-zA-Z]{3,}", str(t).lower()) if w not in STOP]
        for n in range(n_min, n_max + 1):
            for i in range(len(kata) - n + 1):
                c[" ".join(kata[i : i + n])] += 1
    return pd.DataFrame(c.most_common(k), columns=["istilah", "jumlah"])


def label_bintang(score):
    """Pemetaan kasar rating bintang ke sentimen: 1-2 negatif, 3 netral, 4-5 positif."""
    return "negative" if score <= 2 else "neutral" if score == 3 else "positive"
