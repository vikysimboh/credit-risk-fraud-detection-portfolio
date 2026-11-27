# BigQuery untuk Portofolio Kredit & Fraud — Viky

Paket siap jalan. Dibuat 21 Nov 2026 dari `data/clean/portfolio.db` (Minggu 1, terverifikasi 12 Nov 2026).
Skill yang dipakai: `bigquery-basics` + `bigquery-ai-ml` (google/skills, sudah ter-install di Muse).

## Yang sudah jadi di VM ini (terverifikasi)

CSV diekspor dari SQLite, jumlah baris cocok dengan database:

| File | Baris data | Ukuran |
|---|---|---|
| `csv/german_credit.csv` | 1.000 | 0,1 MB |
| `csv/creditcard_fraud.csv` | 284.807 | 145 MB |
| `csv/lending_club_key.csv` | 2.260.701 | 319 MB |
| **Total** | **2.546.508** | **463 MB** |

Catatan: ekspor pertama ke `/tmp` GAGAL — `/tmp` di VM ini hanya 512 MB (tmpfs).
Ekspor ulang ke folder ini (disk home 136 GB kosong) berhasil. Jangan ekspor ke `/tmp`.

## Yang BELUM bisa dibuat dari VM ini (jujur)

Dataset BigQuery live **belum dibuat**. Alasannya:
- `gcloud` / `bq` **tidak ter-install** di VM ini.
- Tidak ada login Google Cloud yang aktif di VM ini — project `n8n-viky` dibuat Viky lewat browser, bukan lewat VM.
- Skill `gcloud` melarang install `gcloud` otomatis tanpa persetujuan eksplisit Viky.

Jadi paket ini adalah **paket siap eksekusi**: jalankan langkah di bawah dari laptop Viky
(yang sudah login Google / punya `gcloud`), atau minta aku jalankan lewat browser
dengan login Viky. Jangan klaim dataset live sudah ada sebelum langkah itu jalan.

## Prasyarat (sekali saja)

1. Project Google Cloud, misal `n8n-viky` (sudah ada, dibuat 19 Nov 2026) — atau project baru.
2. Billing aktif di project itu (BigQuery butuh billing; free tier: 10 GB storage + 1 TB query/bulan gratis).
3. `gcloud` ter-install + login: `gcloud auth login`, lalu `gcloud config set project n8n-viky`.
4. API BigQuery aktif (perintahnya ada di `load_bigquery.sh` langkah 1).

## Cara jalan (3 langkah)

```bash
# 1. Dari folder bigquery/ ini, aktifkan API + buat dataset
bash load_bigquery.sh
#    Dataset: credit_fraud_portfolio, lokasi US
#    Script ini: enable bigquery.googleapis.com, bq mk dataset,
#    lalu bq load 3 tabel dari csv/ dengan skema di schemas/

# 2. Jalankan EDA Minggu 2 di BigQuery (Console > BigQuery Studio, atau bq query)
#    File: sql/week2_eda_bigquery.sql
#    Hasil yang diharapkan (sama seperti SQLite Minggu 2):
#    - German: checking A11 default 49,3% (135/274), A14 11,7% (46/394)
#    - Fraud ULB: raw 492/284.807 (0,173%), dedup 473/283.726 (0,167%)
#    - Lending Club: Charged Off grade A 6,04% -> G 49,93%; term 60 bln 32,45% vs 36 bln 15,99%

# 3. (Opsional) AI/ML langsung dari SQL — file: sql/ai_ml_bigquery.sql
#    ML.DESCRIBE_DATA, ML.CORRELATION, AI.KEY_DRIVERS,
#    AI.FORECAST (per jam, fraud), AI.DETECT_ANOMALIES, AI.PREDICT (German, split 80/20)
#    Semua sintaks diambil dari referensi skill bigquery-ai-ml, bukan dari hafalan.
```

Ganti `PROJECT_ID` di awal `load_bigquery.sh` dan di query SQL
(`PROJECT_ID.credit_fraud_portfolio.tabel`) dengan project ID Viky sebelum jalan.

## Struktur paket

```
bigquery/
  README.md                  <- file ini
  csv/                       <- 3 CSV terverifikasi (463 MB, jangan dihapus sebelum load)
    german_credit.csv
    creditcard_fraud.csv
    lending_club_key.csv
  schemas/                   <- skema BigQuery JSON per tabel
  export_from_sqlite.py      <- script ekspor (sudah dijalankan, bisa diulang)
  load_bigquery.sh           <- enable API + buat dataset + bq load 3 tabel
  sql/
    week2_eda_bigquery.sql   <- 3 query EDA Minggu 2, versi BigQuery Standard SQL
    ai_ml_bigquery.sql       <- 6 query AI/ML BigQuery
```

## Keputusan data yang dipertahankan

- Duplikat fraud ULB 1.081 baris **belum dihapus** di CSV ini — sesuai keputusan Viky
  13 Nov 2026 ("Belum, biarkan dulu"). Tabel `creditcard_fraud` = data mentah 284.807 baris.
  Query dedup di `week2_eda_bigquery.sql` no. 2 menghitung versi dedup tanpa mengubah tabel.
- Kolom sensitif German (`personal_status`, `foreign_worker`) **tidak dipakai**
  sebagai fitur di `AI.PREDICT` — hanya untuk uji fairness, sesuai kamus data.
- `lending_club_key` hanya 19 kolom kunci, bukan 151 kolom mentah — sama seperti `portfolio.db`.
  Kolom pasca-pinjaman (total pembayaran, sisa pokok) tidak dipakai sebagai fitur (anti-leakage).
