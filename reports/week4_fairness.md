# Laporan Minggu 4 — Uji Fairness (German Credit)
Dijalankan: notebooks/03_fairness.py (30 Nov 2026). Model: Logistic Regression Minggu 3, threshold 0,50, split yang sama.
Atribut sensitif TIDAK dipakai sebagai fitur — hanya untuk audit.

## 1. Base rate per kelompok (data penuh 1.000 baris, konteks)
- personal_status:
  - A91 (male, divorced/separated): n=50, default 40.0%
  - A92 (female, divorced/separated/married): n=310, default 35.2%
  - A93 (male, single): n=548, default 26.6%
  - A94 (male, married/widowed): n=92, default 27.2%
- foreign_worker:
  - A201 (foreign worker: yes): n=963, default 30.7%
  - A202 (foreign worker: no): n=37, default 10.8%

## 2. Audit pada test set (200 baris)
Selection rate = proporsi diprediksi default. Parity ratio vs kelompok terbesar; <0,80 menandai perlu ditinjau (four-fifths rule, pembanding saja).

### personal_status (referensi: A93)
- A91 (male, divorced/separated): n=9, default aktual 33.3%, selection 55.6%, TPR 1.00, FPR 0.33, precision 0.60, parity 1.2855, (TP 3 FP 2 FN 0 TN 4)
- A92 (female, divorced/separated/married): n=61, default aktual 32.8%, selection 47.5%, TPR 0.85, FPR 0.29, precision 0.59, parity 1.1, (TP 17 FP 12 FN 3 TN 29)
- A93 (male, single): n=118, default aktual 28.8%, selection 43.2%, TPR 0.79, FPR 0.29, precision 0.53, parity 1.0, (TP 27 FP 24 FN 7 TN 60)
- A94 (male, married/widowed): n=12, default aktual 25.0%, selection 25.0%, TPR 0.67, FPR 0.11, precision 0.67, parity 0.5784, (TP 2 FP 1 FN 1 TN 8)

### foreign_worker (referensi: A201)
- A201 (foreign worker: yes): n=194, default aktual 30.4%, selection 44.3%, TPR 0.81, FPR 0.28, precision 0.56, parity 1.0, (TP 48 FP 38 FN 11 TN 97)
- A202 (foreign worker: no): n=6, default aktual 16.7%, selection 33.3%, TPR 1.00, FPR 0.20, precision 0.50, parity 0.7519, (TP 1 FP 1 FN 0 TN 4)

## 3. Catatan kejujuran
- Kelompok test kecil: selisih 2–3 baris sudah menggeser rate belasan persen. Jangan baca angka ini sebagai bukti diskriminasi.
- Model TIDAK memakai personal_status / foreign_worker sebagai fitur, tapi fitur lain (mis. checking_status, employment, housing) bisa berkorelasi dengan kelompok — itu yang audit ini periksa.
- Fraud (ULB) dan Lending Club tidak diaudit: tidak ada atribut sensitif pada kolom yang dipakai (V1–V28 anonim; LC hanya kolom kunci).
- Langkah berikut bila ketimpangan berlanjut: threshold per kelompok, reweighting, atau kumpulkan data lebih besar — semua butuh keputusan bisnis, bukan sekadar tuning.
