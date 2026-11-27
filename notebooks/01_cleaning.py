"""
01_cleaning.py — Minggu 1: Cleaning dataset asli
Analisis Risiko Kredit & Deteksi Fraud Perbankan (portofolio Viky)

Menjalankan:
    python notebooks/01_cleaning.py

Yang dilakukan per dataset:
  - muat file dari data/raw/
  - hitung baris/kolom, missing values, duplikat
  - buat target sesuai definisi dokumen (§4):
      German Credit : default = 1 bila class == 2 (Bad), 0 bila class == 1 (Good)
      ULB Fraud     : Class sudah 0/1
      Lending Club  : default = 1 bila loan_status in (Charged Off, Default),
                      0 bila Fully Paid; Current/lainnya dikeluarkan dari latih
  - simpan tabel bersih ke data/clean/ + SQLite data/clean/portfolio.db
  - tulis ringkasan ke reports/cleaning_summary.md

Lending Club (2,26 juta baris x 151 kolom, 1,67 GB) TIDAK dimuat penuh ke
memori: dibaca per chunk (hanya kolom kunci) untuk ringkasan + dimuat ke
SQLite per chunk. Bila file belum lengkap/ belum ada, skrip melewatinya
dengan peringatan — bukan error.
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
REPORTS = BASE / "reports"
DB = CLEAN / "portfolio.db"

GERMAN_COLS = [
    "checking_status", "duration", "credit_history", "purpose",
    "credit_amount", "savings_status", "employment",
    "installment_commitment", "personal_status", "other_parties",
    "residence_since", "property_magnitude", "age",
    "other_payment_plans", "housing", "existing_credits", "job",
    "num_dependents", "own_telephone", "foreign_worker", "class",
]

# Kolom kunci Lending Club untuk Minggu 2-3 (dari 151 kolom mentah)
LC_KEY_COLS = [
    "loan_amnt", "funded_amnt", "term", "int_rate", "installment",
    "grade", "sub_grade", "emp_length", "home_ownership", "annual_inc",
    "verification_status", "issue_d", "loan_status", "purpose", "dti",
    "delinq_2yrs", "revol_util", "total_acc",
    "fico_range_low", "fico_range_high",
]

lines = []


def log(msg: str) -> None:
    print(msg)
    lines.append(msg)


def summarise(name: str, df: pd.DataFrame, target: str | None = None) -> None:
    log(f"\n## {name}")
    log(f"- Baris x kolom: {df.shape[0]:,} x {df.shape[1]}")
    log(f"- Missing values total: {int(df.isna().sum().sum()):,}")
    log(f"- Baris duplikat penuh: {int(df.duplicated().sum()):,}")
    if target and target in df.columns:
        vc = df[target].value_counts(dropna=False)
        log(f"- Distribusi target `{target}`:")
        for val, cnt in vc.items():
            log(f"  - {val}: {cnt:,} ({cnt / len(df) * 100:.2f}%)")


def clean_german() -> None:
    path = RAW / "german.data"
    if not path.exists():
        log("\n## German Credit\n- SKIP: data/raw/german.data belum ada.")
        return
    df = pd.read_csv(path, sep=r"\s+", header=None, names=GERMAN_COLS)
    df["default"] = (df["class"] == 2).astype(int)
    summarise("German Credit (UCI Statlog)", df, target="default")
    out = CLEAN / "german_credit_clean.csv"
    df.to_csv(out, index=False)
    log(f"- Disimpan: data/clean/german_credit_clean.csv")
    with sqlite3.connect(DB) as con:
        df.to_sql("german_credit", con, if_exists="replace", index=False)
    log("- Disimpan: tabel `german_credit` di data/clean/portfolio.db")


def clean_fraud() -> None:
    path = RAW / "creditcard.csv"
    if not path.exists():
        log("\n## Credit Card Fraud ULB\n- SKIP: data/raw/creditcard.csv belum ada.")
        return
    df = pd.read_csv(path)
    summarise("Credit Card Fraud ULB", df, target="Class")
    with sqlite3.connect(DB) as con:
        df.to_sql("creditcard_fraud", con, if_exists="replace", index=False)
    log("- Disimpan: tabel `creditcard_fraud` di data/clean/portfolio.db")
    log("- (File mentah 144 MB tidak diduplikasi ke data/clean/.)")


def clean_lending_club() -> None:
    path = RAW / "accepted_2007_to_2018Q4.csv"
    log("\n## Lending Club 2007-2018")
    if not path.exists():
        log("- SKIP: data/raw/accepted_2007_to_2018Q4.csv belum ada.")
        return
    size = path.stat().st_size
    log(f"- Ukuran file: {size:,} byte (~{size / 1e9:.2f} GB)")
    if size < 1_600_000_000:
        log("- PERINGATAN: file belum lengkap (harapan ~1.675.133.810 byte) "
            "— unduhan mungkin masih berjalan. Dilewati dulu.")
        return
    header = pd.read_csv(path, nrows=0)
    log(f"- Jumlah kolom: {len(header.columns)}")
    missing_cols = [c for c in LC_KEY_COLS if c not in header.columns]
    if missing_cols:
        log(f"- Kolom kunci yang TIDAK ditemukan: {missing_cols}")

    # Ringkasan per chunk (hemat memori): distribusi loan_status + missing
    # pada kolom kunci, tanpa memuat 2,26 juta x 151 kolom sekaligus.
    n_rows = 0
    status_counts: dict = {}
    missing = {c: 0 for c in LC_KEY_COLS if c in header.columns}
    for chunk in pd.read_csv(path, usecols=lambda c: c in LC_KEY_COLS,
                             chunksize=200_000, low_memory=False):
        n_rows += len(chunk)
        for val, cnt in chunk["loan_status"].value_counts(dropna=False).items():
            status_counts[val] = status_counts.get(val, 0) + int(cnt)
        for c in missing:
            missing[c] += int(chunk[c].isna().sum())
    log(f"- Baris data: {n_rows:,}")
    log("- Distribusi `loan_status`:")
    for val, cnt in sorted(status_counts.items(), key=lambda kv: -kv[1]):
        log(f"  - {val}: {cnt:,} ({cnt / n_rows * 100:.2f}%)")
    charged = status_counts.get("Charged Off", 0) + status_counts.get("Default", 0)
    paid = status_counts.get("Fully Paid", 0)
    resolved = charged + paid
    if resolved:
        log(f"- Default rate (Charged Off+Default / Fully Paid+Charged Off+Default): "
            f"{charged / resolved * 100:.2f}%  ({charged:,} / {resolved:,})")
    log("- Missing values pada kolom kunci (dari total baris):")
    for c, cnt in sorted(missing.items(), key=lambda kv: -kv[1])[:8]:
        log(f"  - {c}: {cnt:,} ({cnt / n_rows * 100:.2f}%)")

    # Muat kolom kunci ke SQLite per chunk (tabel lending_club_key).
    with sqlite3.connect(DB) as con:
        con.execute("DROP TABLE IF EXISTS lending_club_key")
        first = True
        for chunk in pd.read_csv(path, usecols=lambda c: c in LC_KEY_COLS,
                                 chunksize=200_000, low_memory=False):
            chunk.to_sql("lending_club_key", con, if_exists="append",
                         index=False)
            first = False
    log("- Disimpan: tabel `lending_club_key` (kolom kunci saja) di "
        "data/clean/portfolio.db")


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    log("# Ringkasan Cleaning — Minggu 1")
    log("Dijalankan: notebooks/01_cleaning.py (12 Nov 2026)")
    clean_german()
    clean_fraud()
    clean_lending_club()
    (REPORTS / "cleaning_summary.md").write_text("\n".join(lines) + "\n",
                                                 encoding="utf-8")
    log("\nRingkasan tersimpan di reports/cleaning_summary.md")


if __name__ == "__main__":
    main()
