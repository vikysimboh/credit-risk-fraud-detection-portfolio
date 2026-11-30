# Analisis Risiko Kredit & Deteksi Fraud Perbankan

Portofolio Data Analis — **Viky Harpen Simboh**.
Tiga dataset nyata, dibersihkan dan dianalisis sendiri, dengan model credit
scoring, deteksi fraud, dan uji fairness. Target: **bangun skill dulu, tanpa
target kerja spesifik** — target kerja ditentukan setelah Minggu 4.

- Dashboard interaktif: https://muse.ai/s/dashboard-risiko-kredit-dan-fraud-xzxz6xdxi2kexycv/FSjST_ruB3j451ZjwxHJdLPjVPHdeFnXKg04pwdOwEc
- Repo GitHub: https://github.com/vikysimboh/credit-risk-fraud-detection-portfolio

> Semua angka di bawah ini dihitung dari dataset asli (Minggu 1–4, Nov 2026),
> bukan angka template. Detail lengkap ada di `reports/`.

## Dataset (terverifikasi)

| Dataset | Baris × kolom | Target |
|---|---|---|
| German Credit (UCI Statlog) | 1.000 × 21 | default 300 (30%) |
| Credit Card Fraud ULB | 284.807 × 31 | fraud 492 (0,173%) |
| Lending Club 2007–2018 | 2.260.701 × 151 | default 19,96% (resolved) |

Catatan kejujuran: dua dataset Kaggle di atas tidak diunduh lewat Kaggle
(butuh login) — dipakai mirror publik yang sah dari sumber yang sama. Lihat
`data/DOWNLOAD.md` untuk tautan resmi Kaggle. Dataset mentah (2,6 GB) tidak
pernah masuk repo publik (lihat `.gitignore`).

## Hasil utama

### Minggu 2 — EDA

- German: `checking_status` sinyal terkuat — saldo giro < 0 DM default 49,3%,
  tanpa rekening giro 11,7%. Default rata-rata: kredit 3.938 vs 2.985 DM,
  durasi 24,9 vs 19,2 bulan.
- Lending Club: default naik monoton menurut grade, A 6,04% → G 49,93%;
  tenor 60 bulan 32,45% vs 36 bulan 15,99%; suku bunga Charged Off 15,71%
  vs Fully Paid 12,62%.
- Fraud ULB: 1.081 baris duplikat penuh (termasuk 19 fraud). Untuk pemodelan
  dibuat tabel dedup `creditcard_fraud_dedup`: 283.726 baris, 473 fraud
  (0,167%). Tabel mentah tidak diubah; split train/test dilakukan setelah
  dedup supaya tidak bocor.

### Minggu 3 — Modelling (split stratified 80/20, random_state=42)

**German Credit — credit scoring** (cost matrix UCI: salah kira Bad sebagai
Good = 5, sebaliknya = 1):

| Model | ROC-AUC | PR-AUC | Precision | Recall | Cost (5:1) |
|---|---|---|---|---|---|
| Logistic Regression ✅ | 0,8099 | 0,6545 | 0,56 | 0,82 | 94 |
| Random Forest | 0,8003 | 0,6712 | 0,71 | 0,42 | 185 |
| HistGradientBoosting | 0,7776 | 0,6068 | 0,54 | 0,50 | 176 |

Cut-off biaya minimum tetap 0,50 (cost 94); Youden J maksimum di 0,55.

**Credit Card Fraud ULB (dedup) — metrik utama PR-AUC:**

| Model | ROC-AUC | PR-AUC | Precision | Recall |
|---|---|---|---|---|
| Random Forest ✅ | 0,9291 | 0,8005 | 0,99 | 0,72 |
| HistGradientBoosting | 0,9694 | 0,7304 | 0,36 | 0,83 |
| Logistic Regression | 0,9657 | 0,6719 | 0,06 | 0,87 |

Simulasi kapasitas alert (Random Forest, populasi penuh, dataset 2 hari):
threshold 0,50 → ~172 alert/hari (recall 0,72); 0,10 → ~218 alert/hari
(recall 0,80); 0,90 → ~95 alert/hari (recall 0,39).

**Lending Club — validasi skala besar** (resolved 1.345.350; sampel
stratified 200.000): HistGradientBoosting ROC-AUC 0,7107, Logistic 0,7062.
Grade dan suku bunga memang sudah merangkum risiko menurut Lending Club.

### Minggu 4 — Fairness (German, Logistic Regression, test set 200 baris)

Atribut sensitif `personal_status` dan `foreign_worker` tidak dipakai sebagai
fitur — hanya untuk audit. Tidak ada bukti diskriminasi yang kuat, tapi ada
dua kelompok kecil yang perlu ditinjau (n kecil, selisih 2–3 baris sudah
menggeser rate belasan persen):

- A94 (male, married/widowed): n=12, parity ratio 0,58 vs A93 (referensi).
- A202 (bukan foreign worker): n=6 di test (n=37 dari 1.000), parity 0,75.
- A95 (female, single) tidak ada sama sekali di dataset ini (0 baris).
- Fraud dan Lending Club tidak diaudit: tidak ada atribut sensitif pada kolom
  yang dipakai (V1–V28 anonim; LC hanya kolom kunci).

## Struktur

```
credit-risk-fraud-detection-portfolio/
├── README.md
├── requirements.txt            (pandas, numpy; scikit-learn untuk modelling)
├── .gitignore                  (data mentah & kredensial tidak pernah masuk repo)
├── data/
│   ├── DOWNLOAD.md             (tautan unduh resmi + langkah manual Kaggle)
│   ├── data_dictionary.md
│   ├── raw/                    (dataset mentah — JANGAN diunggah ke repo publik)
│   └── clean/                  (portfolio.db + german_credit_clean.csv)
├── notebooks/
│   ├── 01_cleaning.py          (Minggu 1)
│   ├── 02_modelling.py         (Minggu 3: scoring + fraud + LC)
│   └── 03_fairness.py          (Minggu 4: uji fairness)
├── sql/                        (Minggu 2: 3 query segmentasi & vintage)
├── bigquery/                   (ekspor CSV + query EDA & AI/ML BigQuery)
├── reports/
│   ├── cleaning_summary.md     (Minggu 1)
│   ├── week2_eda.md            (Minggu 2)
│   ├── week3_modelling.md      (Minggu 3)
│   ├── week3_metrics.json
│   ├── week4_fairness.md       (Minggu 4)
│   ├── week4_metrics.json
│   └── week4_final.md          (ringkasan akhir Minggu 1–4)
└── files/                      (dokumen/kode/dashboard awal — arsip)
```

## Cara menjalankan

```bash
pip install -r requirements.txt
pip install scikit-learn==1.5.2   # untuk Minggu 3–4
python notebooks/01_cleaning.py   # Minggu 1 (butuh data/raw/)
python notebooks/02_modelling.py  # Minggu 3
python notebooks/03_fairness.py   # Minggu 4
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

## Status 4 minggu

- **Minggu 1** — Setup repo, unduh 3 dataset, muat ke database, cleaning,
  kamus data. ✅
- **Minggu 2** — Query SQL segmentasi & vintage; EDA lengkap; grafik temuan. ✅
- **Minggu 3** — Credit scoring (3 model), analisis cut-off; fraud detection
  + simulasi kapasitas alert. ✅
- **Minggu 4** — Dashboard 3 halaman, uji fairness, README, video demo,
  laporan diperbarui dengan angka hasil sendiri. ✅ (dashboard + fairness +
  README + laporan akhir selesai 30 Nov 2026; naskah demo di `reports/`)
