# Analisis Risiko Kredit & Deteksi Fraud Perbankan — Repo Lokal Minggu 1

Portofolio Data Analis Viky. Target sasaran: **bangun skill dulu, tanpa target
kerja spesifik** — target kerja ditentukan setelah Minggu 4.

Dokumen project lengkap (16 halaman), dataset contoh sintetis, kode Python, dan
dashboard interaktif ada di folder `files/` (tidak diubah dalam Minggu 1).
Semua angka di dokumen/dashboard itu masih **template** dan wajib diganti
hasil analisis dataset asli di bawah ini.

## Status Minggu 1 (12 Nov 2026)

| Dataset | Status | Baris × kolom (terverifikasi) | File |
|---|---|---|---|
| German Credit (UCI, Statlog) | ✅ Berhasil diunduh | 1.000 × 21 (20 atribut + label) | `data/raw/german.data` |
| Credit Card Fraud ULB (mirror publik TensorFlow dari dataset Kaggle `mlg-ulb/creditcardfraud`) | ✅ Berhasil diunduh | 284.807 × 31 (Time, V1–V28, Amount, Class) | `data/raw/creditcard.csv` |
| Lending Club 2007–2018 (mirror publik Hugging Face `codesignal/lending-club-loan-accepted`, lisensi CC0) | ✅ Berhasil diunduh | 2.260.701 × 151 | `data/raw/accepted_2007_to_2018Q4.csv` |

> Catatan kejujuran: dua dataset Kaggle di atas **tidak** diunduh lewat Kaggle
> (butuh akun/login Kaggle) — dipakai mirror publik yang sah dari sumber yang
> sama. Lihat `data/DOWNLOAD.md` untuk tautan resmi Kaggle dan cara unduh
> langsung dari Kaggle bila Viky mau.

Hasil cleaning Minggu 1: jalankan `python notebooks/01_cleaning.py`.
Ringkasan tersimpan di `reports/cleaning_summary.md` dan tabel bersih di
`data/clean/` + database SQLite `data/clean/portfolio.db`.

## Struktur

```
credit-risk-fraud-detection-portfolio/
├── README.md                  (file ini)
├── requirements.txt
├── .gitignore                 (data mentah & kredensial tidak pernah masuk repo)
├── data/
│   ├── DOWNLOAD.md            (tautan unduh resmi + langkah manual Kaggle)
│   ├── data_dictionary.md     (kamus data awal 3 dataset)
│   ├── raw/                   (dataset mentah, JANGAN diunggah ke repo publik)
│   │   ├── german.data / german.doc
│   │   ├── creditcard.csv
│   │   └── accepted_2007_to_2018Q4.csv
│   └── clean/                 (hasil cleaning Minggu 1 + portfolio.db)
├── notebooks/
│   └── 01_cleaning.py         (skrip cleaning Minggu 1; versi .ipynb menyusul di Minggu 2)
├── sql/                       (Minggu 2: 3 query segmentasi & vintage)
├── reports/
│   └── cleaning_summary.md    (ringkasan hasil cleaning)
└── files/                     (dokumen/kode/dashboard yang sudah ada — tidak diubah)
```

## Cara menjalankan cleaning

```bash
pip install -r requirements.txt
python notebooks/01_cleaning.py
```

## Dataset & atribusi

- **German Credit** — UCI Machine Learning Repository, Statlog (German Credit
  Data). Sumber: https://archive.ics.uci.edu/dataset/31/german+credit+data
  dan mirror Kaggle: https://www.kaggle.com/datasets/uciml/german-credit
- **Lending Club Loan Data 2007–2018** — Kaggle
  `wordsforthewise/lending-club` (CC0). Mirror publik yang dipakai:
  Hugging Face `codesignal/lending-club-loan-accepted`.
  Kaggle resmi: https://www.kaggle.com/datasets/wordsforthewise/lending-club
- **Credit Card Fraud Detection** — MLG ULB / Worldline, via Kaggle
  `mlg-ulb/creditcardfraud`. Mirror publik yang dipakai:
  https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv
  Kaggle resmi: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

Periksa lisensi masing-masing dataset sebelum publikasi, cantumkan atribusi,
dan **jangan pernah mengunggah ulang dataset mentah ke repositori publik**
bila lisensinya tidak mengizinkan — cukup tautkan sumbernya.

## Langkah Minggu 1 yang masih menunggu Viky

1. **(Opsional) Unduh langsung dari Kaggle** bila mau file persis dari Kaggle:
   buat akun Kaggle gratis → buka tautan dataset di `data/DOWNLOAD.md` →
   Download → letakkan file di `data/raw/` (nama file sama seperti di atas).
   Tidak wajib — mirror publik di atas sudah berisi data yang sama.
2. **Buat akun Kaggle** bila belum punya, untuk Minggu 2–3 (mengunduh versi
   terbaru / dataset lain).
3. **(Nanti, setelah repo GitHub terverifikasi)** pindahkan struktur ini ke
   repo GitHub `credit-fraud-risk-analysis`. Akses GitHub Viky belum
   terverifikasi, jadi Minggu 1 ini repo lokal saja.

## Rencana 4 minggu (dari §12 dokumen)

- **Minggu 1** — Setup repo, unduh 3 dataset, muat ke database, cleaning,
  kamus data. ✅ (repo lokal; GitHub menyusul)
- **Minggu 2** — Query SQL segmentasi & vintage; EDA lengkap; grafik temuan.
- **Minggu 3** — Credit scoring (3 model), analisis cut-off; fraud detection
  + simulasi kapasitas alert.
- **Minggu 4** — Dashboard 3 halaman, uji fairness, README, video demo,
  laporan diperbarui dengan angka hasil sendiri.
