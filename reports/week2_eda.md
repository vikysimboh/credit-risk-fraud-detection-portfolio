# Minggu 2 — EDA (disiapkan 13 Nov 2026)

Sumber data: `data/clean/portfolio.db` (Minggu 1, terverifikasi 12 Nov 2026).
Semua angka di bawah dihitung ulang dari database itu pada 13 Nov 2026 — bukan dari dokumen contoh.

## 1. Keputusan duplikat Credit Card Fraud ULB — HAPUS untuk pemodelan

- Total baris: 284.807 → baris unik: 283.726. Kelebihan duplikat penuh: **1.081 baris**.
- Grup duplikat: 773 grup (760 grup normal = 1.062 baris kelebihan; 13 grup fraud = 19 baris kelebihan).
- Duplikatnya identik di **semua** kolom, termasuk `Time`, V1–V28, dan `Amount`.
  Dua transaksi asli yang terpisah hampir tidak mungkin punya detik, nilai PCA, dan nominal yang persis sama — jadi ini artefak penggandaan data, bukan dua transaksi nyata.
- Dampak bila dihapus: fraud 492 → **473**, fraud rate 0,173% → **0,167%**. Dampak kecil pada rate, tapi penting untuk model: baris fraud yang digandakan bisa bocor ke train/test dan menggelembungkan skor.
- **Keputusan yang diusulkan: hapus duplikat penuh (`SELECT DISTINCT *`) untuk analisis/model Minggu 2 ke depan, tapi tetap catat angka mentah 284.807 / 492 di laporan.** Tabel mentah di `portfolio.db` tidak diubah dalam langkah ini.

## 2. Temuan EDA utama

### German Credit (1.000 baris, default 30%)
- `checking_status` adalah sinyal terkuat:
  - A11 (saldo < 0 DM): default **49,3%** (135 dari 274)
  - A12 (0–200 DM): 39,0% (105 dari 269)
  - A13 (>= 200 DM): 22,2% (14 dari 63)
  - A14 (tanpa rekening giro): 11,7% (46 dari 394)
- Rata-rata peminjam default vs tidak default: jumlah kredit 3.938 vs 2.985 DM; durasi 24,9 vs 19,2 bulan; umur 34,0 vs 36,2 tahun.
- Catatan: kode `purpose` (A40 dst.) belum dipetakan ke label di file ini — jangan pakai label purpose sebelum dicek ke `german.doc`.

### Credit Card Fraud ULB (setelah pembahasan di atas)
- Rata-rata Amount: fraud $122,21 vs normal $88,29. Maksimum fraud $2.125,87 — jauh di bawah maksimum normal $25.691,16.

### Lending Club 2007–2018 (pinjaman yang sudah selesai: Fully Paid vs Charged Off)
- Default (Charged Off) naik monoton menurut grade: A **6,04%** → B 13,39% → C 22,44% → D 30,38% → E 38,48% → F 45,20% → G **49,93%**.
- Jangka waktu: 60 bulan **32,45%** vs 36 bulan **15,99%**.
- Rata-rata `int_rate`: Charged Off 15,71% vs Fully Paid 12,62% vs Current 12,77%.

## 3. Tiga query SQL Minggu 2 (siap dijalankan di `portfolio.db`)

Lihat `sql/week2_eda.sql` di repo ini.

1. Default rate German Credit menurut `checking_status`.
2. Fraud rate ULB sebelum vs sesudah deduplikasi.
3. Default rate Lending Club menurut `grade` dan `term` (hanya pinjaman selesai).

## Langkah berikutnya (butuh keputusan Viky)
- Setuju hapus duplikat ULB untuk pemodelan? Kalau ya, langkah berikut adalah membuat tabel bersih `creditcard_fraud_dedup` dan lanjut ke credit scoring / model fraud Minggu 3–4.
- GitHub masih menunggu verifikasi akses (status Minggu 1) — repo tetap lokal sampai itu selesai.
