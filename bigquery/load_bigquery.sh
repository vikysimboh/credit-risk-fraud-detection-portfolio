#!/bin/bash
# Load 3 tabel portofolio ke BigQuery.
# Jalankan dari folder bigquery/ ini, di mesin yang sudah login gcloud.
# GANTI PROJECT_ID di bawah dengan project ID Viky (misal: n8n-viky).
# Perintah di sini mengikuti skill bigquery-basics + gcloud:
#   - validasi sintaks dulu dengan `gcloud help` / `bq help` sebelum jalan
#     (bq help mk, bq help load) — jangan hafal flag dari ingatan.
#   - selalu pakai --project eksplisit, --quiet untuk perintah non-interaktif.
set -e
PROJECT_ID="n8n-viky"
DATASET="credit_fraud_portfolio"
LOCATION="US"

# 1. Aktifkan BigQuery API (butuh persetujuan user: ini mengubah project + bisa menimbulkan biaya)
gcloud services enable bigquery.googleapis.com --project="${PROJECT_ID}" --quiet

# 2. Buat dataset (lokasi US, sesuai contoh skill bigquery-basics)
bq mk --dataset --location="${LOCATION}" --project_id="${PROJECT_ID}" "${PROJECT_ID}:${DATASET}"

# 3. Load 3 tabel dari csv/ (header baris 1, autodetect dimatikan — pakai skema di schemas/)
bq load --project_id="${PROJECT_ID}" --quiet \
  --source_format=CSV --skip_leading_rows=1 \
  "${PROJECT_ID}:${DATASET}.german_credit" \
  csv/german_credit.csv schemas/german_credit.json

bq load --project_id="${PROJECT_ID}" --quiet \
  --source_format=CSV --skip_leading_rows=1 \
  "${PROJECT_ID}:${DATASET}.creditcard_fraud" \
  csv/creditcard_fraud.csv schemas/creditcard_fraud.json

bq load --project_id="${PROJECT_ID}" --quiet \
  --source_format=CSV --skip_leading_rows=1 \
  "${PROJECT_ID}:${DATASET}.lending_club_key" \
  csv/lending_club_key.csv schemas/lending_club_key.json

# 4. Cek jumlah baris (harus: 1000 / 284807 / 2260701)
bq query --project_id="${PROJECT_ID}" --use_legacy_sql=false \
  "SELECT 'german_credit' AS tabel, COUNT(*) AS n FROM \`${PROJECT_ID}.${DATASET}.german_credit\` UNION ALL SELECT 'creditcard_fraud', COUNT(*) FROM \`${PROJECT_ID}.${DATASET}.creditcard_fraud\` UNION ALL SELECT 'lending_club_key', COUNT(*) FROM \`${PROJECT_ID}.${DATASET}.lending_club_key\`"
