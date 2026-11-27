# Cara Mengunduh Dataset (resmi & mirror publik)

## Yang sudah diunduh (12 Nov 2026) — tidak perlu diunduh ulang

| Dataset | File di `data/raw/` | Sumber unduhan yang dipakai | Tautan resmi Kaggle |
|---|---|---|---|
| German Credit | `german.data`, `german.doc` | UCI ML Repository (langsung, tanpa login) | https://www.kaggle.com/datasets/uciml/german-credit |
| Credit Card Fraud ULB | `creditcard.csv` (144 MB) | Mirror publik TensorFlow dari dataset Kaggle yang sama | https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud |
| Lending Club 2007–2018 | `accepted_2007_to_2018Q4.csv` (1,67 GB) | Mirror publik Hugging Face `codesignal/lending-club-loan-accepted` (lisensi CC0, sama dengan Kaggle) | https://www.kaggle.com/datasets/wordsforthewise/lending-club |

## Bila Viky mau file persis dari Kaggle (opsional, tidak wajib)

Kaggle butuh akun gratis — jangan buat akun atau minta kredensial lewat
chat; Viky yang melakukannya sendiri:

1. Buat akun Kaggle gratis di https://www.kaggle.com/account/register
2. Buka tautan dataset di tabel atas → klik **Download**.
3. Untuk Lending Club, file unduhannya bernama
   `accepted_2007_to_2018Q4.csv` (di dalam zip `lending-club.zip`).
   Untuk ULB, file-nya `creditcard.csv`.
   Untuk German Credit, file-nya `german.csv`.
4. Letakkan file hasil unduhan di `data/raw/` dengan nama yang sama seperti
   di tabel, lalu jalankan ulang `python notebooks/01_cleaning.py` untuk
   verifikasi jumlah baris/kolom.

Alternatif lewat Kaggle CLI (setelah login Kaggle dan memasang API token
sendiri di `~/.kaggle/kaggle.json`):

```bash
pip install kaggle
kaggle datasets download -d mlg-ulb/creditcardfraud -p data/raw --unzip
kaggle datasets download -d wordsforthewise/lending-club -p data/raw --unzip
kaggle datasets download -d uciml/german-credit -p data/raw --unzip
```

## Lisensi

- German Credit (UCI Statlog): dataset publik untuk riset; cantumkan atribusi UCI.
- Lending Club (Kaggle `wordsforthewise/lending-club`): **CC0 1.0 Universal**.
- Credit Card Fraud ULB: dataset publik MLG ULB / Worldline; fitur V1–V28
  sudah dianonimkan lewat PCA. Jangan unggah ulang dataset mentah ke repo
  publik — cukup tautkan sumbernya.
