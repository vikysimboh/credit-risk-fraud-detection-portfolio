# Laporan Akhir — Analisis Risiko Kredit & Deteksi Fraud Perbankan

Portofolio Data Analis Viky Harpen Simboh. Selesai Minggu 1–4, 30 Nov 2026.
Semua angka dihitung dari dataset asli — bukan template.

- Dashboard: https://muse.ai/s/dashboard-risiko-kredit-dan-fraud-xzxz6xdxi2kexycv/FSjST_ruB3j451ZjwxHJdLPjVPHdeFnXKg04pwdOwEc
- Repo: https://github.com/vikysimboh/credit-risk-fraud-detection-portfolio
- Laporan per minggu: `cleaning_summary.md` (M1), `week2_eda.md` (M2),
  `week3_modelling.md` + `week3_metrics.json` (M3),
  `week4_fairness.md` + `week4_metrics.json` (M4)
- Kode: `notebooks/01_cleaning.py`, `02_modelling.py`, `03_fairness.py`

## 1. Dataset

| Dataset | Ukuran terverifikasi | Target |
|---|---|---|
| German Credit (UCI Statlog) | 1.000 × 21 | default 300 (30%) |
| Credit Card Fraud ULB | 284.807 × 31 | fraud 492 (0,173%) |
| Lending Club 2007–2018 | 2.260.701 × 151 | default 19,96% (resolved) |

Dua dataset Kaggle dipakai lewat mirror publik yang sah (butuh login Kaggle
untuk unduh langsung); tautan resmi di `data/DOWNLOAD.md`. Dataset mentah
2,6 GB tidak masuk repo publik.

## 2. Temuan EDA (Minggu 2)

- German: `checking_status` sinyal terkuat — saldo giro < 0 DM default 49,3%,
  0–200 DM 39,0%, ≥ 200 DM 22,2%, tanpa rekening giro 11,7%. Peminjam default:
  kredit rata-rata 3.938 vs 2.985 DM, durasi 24,9 vs 19,2 bulan.
- Lending Club: default naik monoton menurut grade A 6,04% → G 49,93%;
  tenor 60 bulan 32,45% vs 36 bulan 15,99%; suku bunga Charged Off 15,71%
  vs Fully Paid 12,62%.
- Fraud: 1.081 baris duplikat penuh. Tabel dedup untuk pemodelan:
  283.726 baris / 473 fraud (0,167%); tabel mentah tidak diubah; split
  setelah dedup (anti-leakage). Rata-rata Amount fraud $122,21 vs normal
  $88,29; fraud terbesar $2.125,87 — jauh di bawah normal $25.691,16.

## 3. Modelling (Minggu 3, split stratified 80/20, random_state=42)

German — Logistic Regression terbaik (ROC-AUC 0,8099; precision 0,56,
recall 0,82; cost 5:1 = 94 pada threshold 0,50, yang juga cut-off biaya
minimum; Youden J maksimum di 0,55). Random Forest PR-AUC sedikit lebih
tinggi (0,6712 vs 0,6545) tapi cost hampir 2x (185).

Fraud — Random Forest terbaik (PR-AUC 0,8005; precision 0,99, recall 0,72
pada 0,50). HGB ROC-AUC tertinggi (0,9694) tapi PR-AUC 0,7304. Logistic
dengan class_weight balanced kebanjiran false positive (1.389 FP).

Simulasi alert (Random Forest, populasi penuh, 2 hari): 0,10 → ~218
alert/hari (recall 0,80); 0,50 → ~172/hari (0,72); 0,90 → ~95/hari (0,39).

Lending Club (sampel stratified 200.000 dari 1.345.350 resolved):
HGB ROC-AUC 0,7107, Logistic 0,7062, PR-AUC ~0,37.

## 4. Fairness (Minggu 4, German, Logistic Regression, test 200 baris)

`personal_status` dan `foreign_worker` tidak dipakai sebagai fitur. Tidak
ada bukti diskriminasi yang kuat. Dua kelompok kecil perlu ditinjau:
A94 (male, married/widowed) n=12, parity 0,58; A202 (bukan foreign worker)
n=6 di test, parity 0,75. A95 (female, single) tidak ada di dataset (0 baris).
Selisih 2–3 baris sudah menggeser rate belasan persen — audit ini sinyal
awal, bukan vonis. Fraud dan Lending Club tidak diaudit (tidak ada atribut
sensitif pada kolom yang dipakai).

## 5. Keterbatasan (jujur)

- German hanya 1.000 baris: selisih kecil antar model bisa jadi noise.
- V1–V28 fraud adalah PCA anonim: interpretasi bisnis per fitur terbatas.
- Lending Club dimodelkan dari sampel 200 ribu, bukan 1,35 juta penuh.
- Grade dan suku bunga Lending Club sudah merangkum risiko — model itu
  memvalidasi pola, bukan menemukan sinyal tersembunyi.
- Audit fairness memakai test set kecil; butuh data lebih besar atau
  cross-validation untuk kesimpulan yang lebih kuat.

## 6. Yang bisa dilanjutkan

- Push `notebooks/02_modelling.py`, `03_fairness.py`, dan laporan Minggu 3–4
  ke GitHub (saat ini sync repo hanya mencakup file Minggu 1–2 + README).
- Tambah grafik EDA ke dashboard; uji threshold per kelompok bila audit
  fairness dilanjutkan; coba model LC pada populasi penuh bila ada waktu.
- Naskah demo video: `reports/week4_demo_script.md` (+ voiceover).
