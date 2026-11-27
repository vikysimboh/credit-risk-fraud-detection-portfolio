"""Ekspor 3 tabel portofolio dari SQLite ke CSV untuk BigQuery load.

Sumber: workspace/goals/credit-risk-fraud-detection-portfolio/data/clean/portfolio.db
Tujuan: workspace/goals/credit-risk-fraud-detection-portfolio/bigquery/csv/
Sudah dijalankan 21 Nov 2026, terverifikasi:
  german_credit      1.000 baris,    0,1 MB
  creditcard_fraud 284.807 baris,  145   MB
  lending_club_key 2.260.701 baris, 319 MB

PENTING: jangan ekspor ke /tmp — /tmp di VM ini hanya 512 MB (tmpfs)
dan ekspor ini total 463 MB, jadi /tmp akan penuh di tengah jalan.
"""
import csv
import os
import sqlite3

BASE = os.path.expanduser(
    "~/workspace/goals/credit-risk-fraud-detection-portfolio"
)
DB = os.path.join(BASE, "data/clean/portfolio.db")
OUT = os.path.join(BASE, "bigquery/csv")
TABLES = ["german_credit", "creditcard_fraud", "lending_club_key"]


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    con = sqlite3.connect(DB)
    for table in TABLES:
        cur = con.execute(f"SELECT * FROM {table}")
        cols = [d[0] for d in cur.description]
        path = os.path.join(OUT, f"{table}.csv")
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(cols)
            writer.writerows(cur)
        print(table, "->", path,
              round(os.path.getsize(path) / 1024 / 1024, 1), "MB")


if __name__ == "__main__":
    main()
