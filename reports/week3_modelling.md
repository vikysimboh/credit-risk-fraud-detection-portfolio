# Laporan Minggu 3 — Modelling
Dijalankan: notebooks/02_modelling.py (30 Nov 2026). Split stratified 80/20, random_state=42.
## 0. Deduplikasi fraud untuk pemodelan
- Tabel mentah `creditcard_fraud` TIDAK diubah: 284,807 baris, 492 fraud (0.173%).
- Tabel baru `creditcard_fraud_dedup`: 283,726 baris, 473 fraud (0.167%).
- Dihapus untuk pemodelan: 1,081 baris duplikat penuh (19 di antaranya fraud).

## 1. German Credit — credit scoring (3 model)
- Data: 1,000 baris; default 300 (30.0%). Split stratified 80/20.
- Fitur sensitif `personal_status` & `foreign_worker` TIDAK dipakai (fairness, Minggu 4). `class` tidak dipakai (itu sumber label).
- Logistic Regression: ROC-AUC 0.8099, PR-AUC 0.6545, akurasi 0.75, precision 0.5568, recall 0.8167, F1 0.6622, confusion TP 49 FP 39 FN 11 TN 101, cost (5:1) 94.
- Random Forest: ROC-AUC 0.8003, PR-AUC 0.6712, akurasi 0.775, precision 0.7143, recall 0.4167, F1 0.5263, confusion TP 25 FP 10 FN 35 TN 130, cost (5:1) 185.
- HistGradientBoosting: ROC-AUC 0.7776, PR-AUC 0.6068, akurasi 0.72, precision 0.5357, recall 0.5, F1 0.5172, confusion TP 30 FP 26 FN 30 TN 114, cost (5:1) 176.
- Model terbaik (ROC-AUC): **Logistic Regression** (0.8099).
- Cut-off biaya minimum (cost 5:1): threshold 0.5, cost 94 (vs 94 pada 0,50), precision 0.5568, recall 0.8167, TP 49 FP 39 FN 11.
- Cut-off Youden J maksimum: threshold 0.55 (J 0.5476, precision 0.5875, recall 0.7833).
- Tabel cut-off lengkap ada di week3_metrics.json (german_cutoff_sweep).

## 2. Credit Card Fraud ULB (dedup) — fraud detection (3 model)
- Data (setelah dedup): 283,726 baris; fraud 473 (0.167%). Split stratified 80/20 SETELAH dedup (anti-leakage).
- Metrik utama: PR-AUC (bukan akurasi — akurasi menipu pada fraud 0,167%).
- Logistic Regression: ROC-AUC 0.9657, PR-AUC 0.6719, precision 0.0564, recall 0.8737, F1 0.1059, TP 83 FP 1389 FN 12 TN 55262.
- Random Forest: ROC-AUC 0.9291, PR-AUC 0.8005, precision 0.9855, recall 0.7158, F1 0.8293, TP 68 FP 1 FN 27 TN 56650.
- HistGradientBoosting: ROC-AUC 0.9694, PR-AUC 0.7304, precision 0.3591, recall 0.8316, F1 0.5016, TP 79 FP 141 FN 16 TN 56510.
- Model terbaik (PR-AUC): **Random Forest** (0.8005).
- Simulasi kapasitas alert (model terbaik, test set):
  Dataset mencakup 2 hari; test adalah 20% sampel acak, jadi alert/hari populasi = alert_test / 0,20 / 2.
  - threshold 0.1: 87 alert di test (precision 0.874, recall 0.800) → ~218 alert/hari pada populasi penuh.
  - threshold 0.2: 80 alert di test (precision 0.925, recall 0.779) → ~200 alert/hari pada populasi penuh.
  - threshold 0.3: 73 alert di test (precision 0.959, recall 0.737) → ~182 alert/hari pada populasi penuh.
  - threshold 0.5: 69 alert di test (precision 0.986, recall 0.716) → ~172 alert/hari pada populasi penuh.
  - threshold 0.7: 59 alert di test (precision 0.983, recall 0.611) → ~148 alert/hari pada populasi penuh.
  - threshold 0.9: 38 alert di test (precision 0.974, recall 0.389) → ~95 alert/hari pada populasi penuh.
- Artinya: threshold rendah menangkap hampir semua fraud tapi membanjiri analis dengan alert; threshold 0,5 jauh lebih hemat dengan recall yang masih tinggi (lihat angka di atas).

## 3. Lending Club — validasi skala besar (2 model, sampel 200rb)
- Pinjaman resolved: 1,345,350 baris; default 268,599 (19.96%). Current / Late / Grace dikeluarkan (label belum final).
- Setelah buang missing pada fitur: 1,266,011 baris (emp_years kosong diisi median saat training).
- Sampel stratified 200.000 baris untuk training (hemat waktu; populasi penuh 1,35 juta). Default sampel 19.53%.
- Logistic Regression: ROC-AUC 0.7062, PR-AUC 0.3652, precision 0.3133, recall 0.6391, F1 0.4205, TP 4993 FP 10942 FN 2820 TN 21245.
- HistGradientBoosting: ROC-AUC 0.7107, PR-AUC 0.3724, precision 0.3078, recall 0.6666, F1 0.4212, TP 5208 FP 11711 FN 2605 TN 20476.
- Catatan: `grade` dan `int_rate` memang sudah merangkum risiko menurut Lending Club, jadi model ini memvalidasi pola, bukan menemukan sinyal baru yang tersembunyi.

## Catatan kejujuran
- Angka di atas dihitung dari `portfolio.db` Minggu 1 + tabel `creditcard_fraud_dedup` baru; bukan angka template dokumen awal.
- German: 1.000 baris itu kecil — selisih ROC-AUC antar model bisa jadi noise. Lending Club (sampel 200rb) adalah cek skala besarnya.
- Fraud: V1–V28 adalah PCA anonim, jadi interpretasi bisnis per fitur terbatas; yang bisa dipegang adalah Amount, Time, dan trade-off precision/recall di simulasi alert.
