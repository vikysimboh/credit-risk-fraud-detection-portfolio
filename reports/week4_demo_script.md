# Naskah Demo Video — Analisis Risiko Kredit & Deteksi Fraud Perbankan

Durasi target: ~2 menit. Format: screen recording dashboard + voiceover.
Voiceover: `week4_demo_voiceover.mp3` (dibuat dari naskah ini).

## Scene 1 — Pembuka (0:00–0:15) — tampilkan halaman judul dashboard

Halo, saya Viky Harpen Simboh. Ini proyek portofolio Data Analyst saya:
Analisis Risiko Kredit dan Deteksi Fraud perbankan, dibangun dari tiga
dataset nyata yang saya bersihkan dan analisis sendiri.

## Scene 2 — Dataset (0:15–0:35) — tampilkan halaman Risiko Kredit

Datanya tiga: German Credit, seribu nasabah dengan tiga ratus gagal bayar.
Credit Card Fraud, dua ratus delapan puluh empat ribu transaksi dengan
empat ratus sembilan puluh dua fraud. Dan Lending Club dua ribu tujuh
sampai dua ribu delapan belas, dua koma dua juta pinjaman.

## Scene 3 — Temuan EDA (0:35–1:00) — grafik checking_status & grade

Yang paling menarik dari eksplorasi datanya: status rekening giro adalah
sinyal terkuat di German Credit. Nasabah dengan saldo di bawah nol
gagal bayarnya empat puluh sembilan persen, sementara yang tanpa rekening
giro cuma sebelas persen. Di Lending Club, gagal bayar naik dari grade A
enam persen sampai grade G hampir lima puluh persen.

## Scene 4 — Modelling kredit (1:00–1:25) — tabel model German

Untuk credit scoring saya membandingkan tiga model. Logistic Regression
yang terbaik, ROC-AUC nol koma delapan satu, dengan threshold nol koma
lima sebagai titik potong yang paling hemat biaya.

## Scene 5 — Fraud (1:25–1:45) — halaman Deteksi Fraud

Untuk deteksi fraud, Random Forest yang terbaik: PR-AUC nol koma delapan
nol, presisi sembilan puluh sembilan persen. Simulasinya: di threshold
nol koma lima, tim analis menerima sekitar seratus tujuh puluh dua alert
per hari.

## Scene 6 — Fairness & penutup (1:45–2:00) — halaman Fairness

Terakhir, saya menguji fairness modelnya. Atribut sensitif seperti status
personal dan pekerja asing tidak dipakai sebagai fitur, dan auditnya tidak
menemukan bukti diskriminasi yang kuat. Semua kode dan laporan ada di
GitHub saya. Terima kasih sudah menonton.

---

Catatan produksi: rekam layar dashboard per scene sesuai petunjuk di atas,
pakai voiceover ini sebagai narasi. Semua angka di naskah sama dengan
laporan Minggu 2–4.
