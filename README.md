# Analisis Sentimen Ulasan Aplikasi Gojek (Bahasa Indonesia)

Analisis sentimen 4.485 ulasan Google Play terbaru untuk aplikasi Gojek. Model yang dipakai adalah RoBERTa berbahasa Indonesia, dan hasilnya ditampilkan di dashboard Streamlit interaktif.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-ff4b4b)
![Hugging Face](https://img.shields.io/badge/Model-IndoRoBERTa-yellow)

## Ringkasan temuan

- **74,1% ulasan bernada negatif.** Positif 20,4% dan netral 5,5%.
- **Keluhan utama adalah sulit mendapat driver dan waktu tunggu yang lama.** Kata yang paling sering muncul di ulasan negatif adalah *driver* (2.223 kali), *lama*, *jam* dan *nunggu*. Frasa teratasnya adalah *dapet/dapat driver*, *nunggu lama* dan *cari driver*.
- **GoFood paling sering disebut** di antara layanan Gojek dalam ulasan negatif, misalnya *driver gofood* dan *pesan gofood*.
- **Porsi ulasan negatif naik setiap minggu.** Pada minggu pertama data (akhir Oktober) porsinya 66%, dan pada pertengahan Desember naik menjadi sekitar 79–80%. Jumlah ulasan per minggu juga naik, dari sekitar 390 menjadi sekitar 820.
- **Prediksi model cocok 78,6% dengan rating bintang.** Model kuat pada kelas negatif dan lemah pada kelas netral.

## Masalah

Ulasan pengguna di Google Play berjumlah ribuan dan sulit dibaca satu per satu. Proyek ini menjawab tiga pertanyaan:

1. Seberapa besar porsi ulasan positif, netral dan negatif?
2. Bagaimana sentimen berubah dari waktu ke waktu?
3. Keluhan apa yang paling sering muncul?

## Data

| Hal | Keterangan |
|---|---|
| Sumber | Google Play, `com.gojek.app` (bahasa `id`, negara `id`) |
| Alat | [`google-play-scraper`](https://pypi.org/project/google-play-scraper/) |
| Jumlah | 5.000 ulasan terbaru diambil, tersisa **4.485** setelah duplikat dan teks kosong dibuang |
| Rentang tanggal | 27 Oktober 2026 – 21 Desember 2026 |
| Kolom | `content` (teks), `score` (bintang 1–5), `at` (waktu) |
| Privasi | Nama pengguna dan foto profil **tidak** disimpan |

Sebaran rating bintang: 1★ 2.541, 2★ 382, 3★ 262, 4★ 160, 5★ 1.140.

Data mentah (`data/`) tidak diunggah ke repositori. Teks ulasan adalah konten milik pengguna Google Play, jadi siapa pun yang ingin mereproduksi hasil bisa menjalankan `scrape.py` sendiri.

## Metode

```
scrape.py  ──►  data/ulasan.csv  ──►  sentimen_colab.ipynb (Colab, GPU)  ──►  data/hasil_sentimen.csv
                                                                                 │
                                                       app.py (Streamlit) ◄──────┤
                                                       buat_grafik.py (PNG) ◄────┘
```

1. **Pengambilan data:** `scrape.py` mengambil ulasan, membuang duplikat dan teks kosong, lalu menyimpan hasilnya.
2. **Klasifikasi sentimen:** `sentimen_colab.ipynb` dijalankan di Google Colab dengan GPU T4. Notebook ini memakai model [`w11wo/indonesian-roberta-base-sentiment-classifier`](https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier) dengan label negative, neutral dan positive. Teks dipotong pada 256 token.
3. **Evaluasi kasar:** prediksi model dibandingkan dengan label dari rating bintang (1–2 negatif, 3 netral, 4–5 positif) lewat confusion matrix.
4. **Analisis keluhan:** kata dan frasa (n-gram 1–3) dihitung dari ulasan negatif setelah stopword bahasa Indonesia sederhana dibuang.
5. **Visualisasi:** `app.py` menampilkan dashboard interaktif, sedangkan `buat_grafik.py` membuat grafik statis untuk README ini.

## Hasil

### Distribusi sentimen
![Distribusi sentimen](gambar/distribusi_sentimen.png)

### Tren per minggu
![Tren mingguan](gambar/tren_mingguan.png)

Data minggu pertama dan minggu terakhir tidak penuh. Minggu terakhir hanya mencakup 21 Desember, sebanyak 90 ulasan.

### Keluhan terbanyak
![Keluhan teratas](gambar/keluhan_teratas.png)

### Model vs rating bintang
![Confusion matrix](gambar/confusion_matrix.png)

| Label dari bintang | Jumlah | Diprediksi sama oleh model |
|---|---|---|
| Negatif (1–2★) | 2.923 | 2.737 (93,6%) |
| Netral (3★) | 262 | 10 (3,8%) |
| Positif (4–5★) | 1.300 | 778 (59,8%) |
| **Total** | **4.485** | **3.525 (78,6%)** |

Rating bintang bukan label yang benar-benar akurat, jadi angka di atas menunjukkan kecocokan, bukan akurasi sesungguhnya.

## Struktur proyek

```
├── scrape.py               # ambil ulasan dari Google Play
├── sentimen_colab.ipynb    # klasifikasi sentimen (Google Colab + GPU)
├── app.py                  # dashboard Streamlit
├── buat_grafik.py          # grafik PNG untuk README
├── teks.py                 # stopword, n-gram, pemetaan bintang
├── gambar/                 # grafik hasil
├── requirements.txt
└── data/                   # tidak ikut di Git (dibuat saat dijalankan)
```

## Cara menjalankan

```bash
git clone https://github.com/Sifaaurahman18/analisis-sentimen-ulasan-gojek.git
cd analisis-sentimen-ulasan-gojek
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scrape.py            # menghasilkan data/ulasan.csv
```

Lalu jalankan klasifikasi di Google Colab:

1. Buka [colab.research.google.com](https://colab.research.google.com), pilih **File > Upload notebook**, lalu pilih `sentimen_colab.ipynb`.
2. Pilih **Runtime > Change runtime type > T4 GPU**.
3. Pilih **Runtime > Run all**, lalu upload `data/ulasan.csv` saat diminta.
4. Simpan file `hasil_sentimen.csv` yang terunduh ke folder `data/`.

```bash
streamlit run app.py        # buka dashboard di browser
python buat_grafik.py       # (opsional) perbarui grafik di folder gambar/
```

Torch dan transformers tidak perlu dipasang di laptop, karena model hanya berjalan di Colab.

## Keterbatasan

- **Model tidak dilatih khusus untuk ulasan Gojek.** Model bisa salah pada bahasa gaul, singkatan dan sarkasme.
- **Ulasan positif yang pendek sering salah label.** Ulasan seperti "mantap" kadang dilabeli netral atau negatif. Dari 1.300 ulasan 4–5★, 361 diprediksi negatif.
- **Kelas netral lemah.** Hanya 10 dari 262 ulasan 3★ yang diprediksi netral, dan sebagian besar diprediksi negatif. Bisa jadi ulasan 3★ memang berisi keluhan, atau model jarang memilih label netral.
- **Rating bintang hanya pembanding kasar.** Ulasan bintang 1 bisa berisi teks netral, dan sebaliknya.
- **Periodenya pendek.** Data hanya mencakup sekitar 8 minggu ulasan terbaru, sehingga tren belum tentu mewakili periode lain. Orang yang kecewa juga cenderung lebih sering menulis ulasan.
- **Topik tidak dipisah.** Ulasan GoRide, GoFood, GoPay dan layanan lain dianalisis bersama.
- **Penghitungan kata sederhana.** Tidak ada stemming atau normalisasi ejaan, sehingga *dapet*, *dapat* dan *dpt* dihitung sebagai kata yang berbeda.
- **Teks panjang dipotong pada 256 token.**

## Pengembangan selanjutnya

- Fine-tune model dengan sampel ulasan Gojek yang dilabeli manual.
- Normalisasi kata tidak baku (misalnya *dapet* dan *dpt* menjadi *dapat*).
- Klasifikasi topik per layanan (GoRide, GoFood, GoPay).
- Penjadwalan scraping otomatis untuk memantau tren jangka panjang.
