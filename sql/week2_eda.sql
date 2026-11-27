-- Minggu 2 — EDA, dijalankan di data/clean/portfolio.db
-- Semua query dihitung dari tabel Minggu 1 (tidak mengubah tabel mentah).

-- 1. German Credit: default rate menurut checking_status
SELECT checking_status,
       COUNT(*) AS n,
       SUM("default") AS n_default,
       ROUND(100.0 * SUM("default") / COUNT(*), 1) AS default_rate_pct
FROM german_credit
GROUP BY checking_status
ORDER BY default_rate_pct DESC;

-- 2. Credit Card Fraud ULB: fraud rate sebelum vs sesudah deduplikasi
SELECT 'raw' AS versi,
       COUNT(*) AS n,
       SUM(Class) AS n_fraud,
       ROUND(100.0 * SUM(Class) / COUNT(*), 3) AS fraud_rate_pct
FROM creditcard_fraud
UNION ALL
SELECT 'dedup' AS versi,
       COUNT(*) AS n,
       SUM(Class) AS n_fraud,
       ROUND(100.0 * SUM(Class) / COUNT(*), 3) AS fraud_rate_pct
FROM (SELECT DISTINCT * FROM creditcard_fraud);

-- 3. Lending Club: Charged Off menurut grade dan term (pinjaman selesai saja)
SELECT grade, term,
       COUNT(*) AS n,
       SUM(CASE WHEN loan_status = 'Charged Off' THEN 1 ELSE 0 END) AS n_charged_off,
       ROUND(100.0 * SUM(CASE WHEN loan_status = 'Charged Off' THEN 1 ELSE 0 END) / COUNT(*), 2) AS charged_off_pct
FROM lending_club_key
WHERE loan_status IN ('Fully Paid', 'Charged Off')
GROUP BY grade, term
ORDER BY grade, term;
