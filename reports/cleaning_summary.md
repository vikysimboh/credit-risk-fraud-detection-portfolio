# Ringkasan Cleaning — Minggu 1
Dijalankan: notebooks/01_cleaning.py (12 Nov 2026)

## German Credit (UCI Statlog)
- Baris x kolom: 1,000 x 22
- Missing values total: 0
- Baris duplikat penuh: 0
- Distribusi target `default`:
  - 0: 700 (70.00%)
  - 1: 300 (30.00%)
- Disimpan: data/clean/german_credit_clean.csv
- Disimpan: tabel `german_credit` di data/clean/portfolio.db

## Credit Card Fraud ULB
- Baris x kolom: 284,807 x 31
- Missing values total: 0
- Baris duplikat penuh: 1,081
- Distribusi target `Class`:
  - 0: 284,315 (99.83%)
  - 1: 492 (0.17%)
- Disimpan: tabel `creditcard_fraud` di data/clean/portfolio.db
- (File mentah 144 MB tidak diduplikasi ke data/clean/.)

## Lending Club 2007-2018
- Ukuran file: 1,675,133,810 byte (~1.68 GB)
- Jumlah kolom: 151
- Baris data: 2,260,701
- Distribusi `loan_status`:
  - Fully Paid: 1,076,751 (47.63%)
  - Current: 878,317 (38.85%)
  - Charged Off: 268,559 (11.88%)
  - Late (31-120 days): 21,467 (0.95%)
  - In Grace Period: 8,436 (0.37%)
  - Late (16-30 days): 4,349 (0.19%)
  - Does not meet the credit policy. Status:Fully Paid: 1,988 (0.09%)
  - Does not meet the credit policy. Status:Charged Off: 761 (0.03%)
  - Default: 40 (0.00%)
  - nan: 33 (0.00%)
- Default rate (Charged Off+Default / Fully Paid+Charged Off+Default): 19.96%  (268,599 / 1,345,350)
- Missing values pada kolom kunci (dari total baris):
  - emp_length: 146,940 (6.50%)
  - revol_util: 1,835 (0.08%)
  - dti: 1,744 (0.08%)
  - delinq_2yrs: 62 (0.00%)
  - total_acc: 62 (0.00%)
  - annual_inc: 37 (0.00%)
  - loan_amnt: 33 (0.00%)
  - funded_amnt: 33 (0.00%)
- Disimpan: tabel `lending_club_key` (kolom kunci saja) di data/clean/portfolio.db

## Catatan
- ULB: 1.081 baris duplikat penuh terdeteksi dan TIDAK dihapus di Minggu 1 —
  bisa jadi transaksi berulang yang sah. Diputuskan di EDA Minggu 2.
- Lending Club: 33 baris tanpa loan_status; 38,85% pinjaman masih Current
  (label belum diketahui) — dikeluarkan dari data latih sesuai §4 dokumen.
- German Credit: tanpa missing value dan tanpa duplikat; default rate 30%.
