# Kamus Data Awal — Minggu 1 (12 Nov 2026)

> Angka baris/kolom di bawah ini **terverifikasi** dari file yang diunduh
> (lihat `reports/cleaning_summary.md`). Definisi kolom mengikuti sumber
> resmi masing-masing dataset.

## 1. German Credit — UCI Statlog (`data/raw/german.data`)

- **Ukuran terverifikasi:** 1.000 baris × 21 kolom (20 atribut + label).
- **Format:** teks dipisah spasi, tanpa header. Nama kolom di bawah adalah
  nama standar dari `german.doc` (file dokumentasi resmi UCI, ikut tersimpan
  di `data/raw/german.doc`).
- **Label:** kolom ke-21, `class`: `1` = Good (tidak default), `2` = Bad
  (default). Di cleaning, dibuat target `default` = 1 bila `class` = 2,
  0 bila `class` = 1.
- **Cost matrix (dari UCI):** salah klasifikasi Bad sebagai Good berbobot 5,
  Good sebagai Bad berbobot 1.

| # | Kolom | Tipe | Keterangan |
|---|---|---|---|
| 1 | checking_status | kategorikal | Status rekening giro (A11: <0 DM, A12: 0–200 DM, A13: ≥200 DM, A14: tidak ada) |
| 2 | duration | numerik | Durasi kredit (bulan) |
| 3 | credit_history | kategorikal | Riwayat kredit (A30–A34) |
| 4 | purpose | kategorikal | Tujuan kredit (A40 mobil baru … A410 lainnya) |
| 5 | credit_amount | numerik | Jumlah kredit (DM) |
| 6 | savings_status | kategorikal | Tabungan/obligasi (A61–A65) |
| 7 | employment | kategorikal | Lama bekerja (A71–A75) |
| 8 | installment_commitment | numerik | Cicilan (% pendapatan) |
| 9 | personal_status | kategorikal | Status personal & jenis kelamin (A91–A95) |
| 10 | other_parties | kategorikal | Debitur lain/penjamin (A101–A103) |
| 11 | residence_since | numerik | Lama tinggal di alamat sekarang |
| 12 | property_magnitude | kategorikal | Properti (A121–A124) |
| 13 | age | numerik | Umur (tahun) |
| 14 | other_payment_plans | kategorikal | Rencana cicilan lain (A141–A143) |
| 15 | housing | kategorikal | Perumahan (A151 sewa, A152 milik sendiri, A153 gratis) |
| 16 | existing_credits | numerik | Jumlah kredit berjalan di bank ini |
| 17 | job | kategorikal | Pekerjaan (A171–A174) |
| 18 | num_dependents | numerik | Jumlah tanggungan |
| 19 | own_telephone | kategorikal | Telepon (A191 tidak ada, A192 ada) |
| 20 | foreign_worker | kategorikal | Pekerja asing (A201 ya, A202 tidak) |
| 21 | class | label | 1 = Good, 2 = Bad |

**Catatan fairness (dari §11 dokumen):** `personal_status` (memuat jenis
kelamin) dan `foreign_worker` adalah atribut sensitif — dipakai hanya untuk
uji fairness, **bukan** sebagai fitur penentu keputusan.

## 2. Credit Card Fraud ULB (`data/raw/creditcard.csv`)

- **Ukuran terverifikasi:** 284.807 baris × 31 kolom.
- **Periode:** transaksi kartu kredit Eropa, September 2013 (2 hari).
- **Target:** `Class` — 0 = normal, 1 = fraud.
- **Keterbatasan:** fitur V1–V28 sudah ditransformasi PCA demi kerahasiaan,
  jadi interpretasi bisnis per fitur terbatas. `Time` (detik sejak transaksi
  pertama) dan `Amount` (nominal) tidak ditransformasi dan masih bermakna.

| Kolom | Tipe | Keterangan |
|---|---|---|
| Time | numerik | Detik sejak transaksi pertama dalam dataset |
| V1–V28 | numerik | Komponen PCA anonim (kerahasiaan) |
| Amount | numerik | Nominal transaksi |
| Class | label | 0 = normal, 1 = fraud |

## 3. Lending Club 2007–2018 (`data/raw/accepted_2007_to_2018Q4.csv`)

- **Ukuran terverifikasi:** 2.260.701 baris × 151 kolom (file 1,67 GB).
- **Lisensi:** CC0 1.0 Universal.
- **Cakupan:** pinjaman yang **diterima** (accepted) 2007–2018 Q4. File
  pinjaman yang ditolak tidak dipakai (tidak ada outcome).
- **Label (sesuai §4 dokumen):** `loan_status` → `default` = 1 bila
  `Charged Off` atau `Default`; 0 bila `Fully Paid`. `Current` dan
  keterlambatan ringan dikeluarkan dari data latih karena label akhirnya
  belum diketahui.
- **Anti-leakage:** kolom yang baru diketahui setelah pinjaman berjalan
  (total pembayaran, sisa pokok terakhir, tanggal pembayaran terakhir)
  **tidak boleh** menjadi fitur.

Kolom kunci yang dipakai di Minggu 2–3 (dipilih dari 151 kolom):

| Kolom | Keterangan |
|---|---|
| loan_amnt, funded_amnt | Jumlah pinjaman / jumlah yang didanai |
| term | Jangka waktu (36 / 60 bulan) |
| int_rate | Suku bunga |
| installment | Cicilan bulanan |
| grade, sub_grade | Grade risiko Lending Club |
| emp_length | Lama bekerja |
| home_ownership | Status kepemilikan rumah |
| annual_inc | Penghasilan tahunan |
| verification_status | Status verifikasi penghasilan |
| issue_d | Bulan penerbitan pinjaman |
| loan_status | Status pinjaman (label) |
| purpose | Tujuan pinjaman |
| dti | Debt-to-income ratio |
| delinq_2yrs | Keterlambatan 2 tahun terakhir |
| revol_util | Utilisasi kredit bergulir (%) |
| total_acc | Total akun kredit |
| fico_range_low / fico_range_high | Rentang skor FICO |

Kamus data lengkap 151 kolom: lihat data dictionary resmi Lending Club
(ikut dalam unduhan Kaggle) — akan dilampirkan di Minggu 2 saat query SQL
dibuat.
