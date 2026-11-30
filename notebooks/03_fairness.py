"""
03_fairness.py — Minggu 4: Uji fairness model credit scoring (German Credit)
Analisis Risiko Kredit & Deteksi Fraud Perbankan (portofolio Viky)

Menjalankan:
    /tmp/portfolio-venv/bin/python notebooks/03_fairness.py

Yang dilakukan:
  - Latih ulang model terbaik Minggu 3 (Logistic Regression, threshold 0,50)
    dengan pipeline & split yang SAMA (stratified 80/20, random_state=42).
    Atribut sensitif TIDAK dipakai sebagai fitur — hanya untuk audit.
  - Audit per kelompok pada TEST SET (200 baris, model belum pernah melihat):
      * personal_status: A91 male divorced/separated, A92 female
        divorced/separated/married, A93 male single, A94 male married/widowed,
        A95 female single (dari german.doc)
      * foreign_worker: A201 ya, A202 tidak
    Metrik per kelompok: n, default rate aktual, selection rate
    (diprediksi default), TPR / recall, FPR, precision.
  - Rasio parity: selection rate kelompok / selection rate kelompok
    referensi (kelompok terbesar). Aturan praktis 80% (four-fifths rule)
    dipakai sebagai pembanding, BUKAN sebagai vonis.
  - Tulis reports/week4_fairness.md + reports/week4_metrics.json.

PERINGATAN JUJUR: test set hanya 200 baris, jadi tiap kelompok kecil
(mis. A95 ~20 baris). Selisih beberapa baris sudah menggeser rate besar.
Angka ini adalah sinyal awal untuk didiskusikan, bukan bukti diskriminasi
yang pasti. Audit yang lebih kuat butuh cross-validation / data lebih besar.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "data" / "clean" / "portfolio.db"
REPORTS = BASE / "reports"
RANDOM_STATE = 42

PERSONAL_LABELS = {
    "A91": "male, divorced/separated",
    "A92": "female, divorced/separated/married",
    "A93": "male, single",
    "A94": "male, married/widowed",
    "A95": "female, single",
}
FOREIGN_LABELS = {"A201": "foreign worker: yes", "A202": "foreign worker: no"}

lines = []
out = {}


def log(msg: str = "") -> None:
    print(msg)
    lines.append(msg)


def group_metrics(df, group_col, y_true, y_pred, labels):
    rows = []
    ref_rate = None
    for code, sub in df.groupby(group_col):
        idx = sub.index
        yt, yp = y_true.loc[idx], y_pred.loc[idx]
        n = len(sub)
        tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
        sel = float(yp.mean())
        tpr = tp / (tp + fn) if (tp + fn) else float("nan")
        fpr = fp / (fp + tn) if (fp + tn) else float("nan")
        prec = tp / (tp + fp) if (tp + fp) else float("nan")
        rows.append({
            "group": code, "label": labels.get(code, code), "n": int(n),
            "base_default_rate": round(float(yt.mean()), 4),
            "selection_rate": round(sel, 4),
            "tpr": round(float(tpr), 4), "fpr": round(float(fpr), 4),
            "precision": round(float(prec), 4),
            "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
        })
    # referensi = kelompok terbesar
    ref = max(rows, key=lambda r: r["n"])
    for r in rows:
        r["parity_ratio_vs_largest"] = (
            round(r["selection_rate"] / ref["selection_rate"], 4)
            if ref["selection_rate"] else None)
    return rows, ref["group"]


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    log("# Laporan Minggu 4 — Uji Fairness (German Credit)")
    log("Dijalankan: notebooks/03_fairness.py (30 Nov 2026). "
        "Model: Logistic Regression Minggu 3, threshold 0,50, split yang sama.")
    log("Atribut sensitif TIDAK dipakai sebagai fitur — hanya untuk audit.")
    with sqlite3.connect(DB) as con:
        df = pd.read_sql("SELECT * FROM german_credit", con)

    num = ["duration", "credit_amount", "installment_commitment",
           "residence_since", "age", "existing_credits", "num_dependents"]
    cat = ["checking_status", "credit_history", "purpose", "savings_status",
           "employment", "other_parties", "property_magnitude",
           "other_payment_plans", "housing", "job", "own_telephone"]
    X = df[num + cat]
    y = df["default"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    # indeks test dalam df asli (untuk gabung atribut sensitif)
    test_idx = X_test.index
    pre = ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])
    pipe = Pipeline([("pre", pre),
                     ("model", LogisticRegression(
                         max_iter=1000, class_weight="balanced",
                         random_state=RANDOM_STATE))])
    pipe.fit(X_train, y_train)
    proba = pipe.predict_proba(X_test)[:, 1]
    y_pred = pd.Series((proba >= 0.50).astype(int), index=test_idx)
    y_true = y.loc[test_idx]
    test_df = df.loc[test_idx]

    log("\n## 1. Base rate per kelompok (data penuh 1.000 baris, konteks)")
    for col, labels in [("personal_status", PERSONAL_LABELS),
                        ("foreign_worker", FOREIGN_LABELS)]:
        log(f"- {col}:")
        for code, sub in df.groupby(col):
            log(f"  - {code} ({labels.get(code, code)}): n={len(sub)}, "
                f"default {sub['default'].mean() * 100:.1f}%")

    log("\n## 2. Audit pada test set (200 baris)")
    log("Selection rate = proporsi diprediksi default. "
        "Parity ratio vs kelompok terbesar; <0,80 menandai perlu ditinjau "
        "(four-fifths rule, pembanding saja).")
    for col, labels in [("personal_status", PERSONAL_LABELS),
                        ("foreign_worker", FOREIGN_LABELS)]:
        rows, ref = group_metrics(test_df, col, y_true, y_pred, labels)
        log(f"\n### {col} (referensi: {ref})")
        for r in rows:
            log(f"- {r['group']} ({r['label']}): n={r['n']}, "
                f"default aktual {r['base_default_rate'] * 100:.1f}%, "
                f"selection {r['selection_rate'] * 100:.1f}%, "
                f"TPR {r['tpr']:.2f}, FPR {r['fpr']:.2f}, "
                f"precision {r['precision']:.2f}, "
                f"parity {r['parity_ratio_vs_largest']}, "
                f"(TP {r['tp']} FP {r['fp']} FN {r['fn']} TN {r['tn']})")
        out[col] = {"reference_group": ref, "groups": rows}

    log("\n## 3. Catatan kejujuran")
    log("- Kelompok test kecil: selisih 2–3 baris sudah menggeser rate "
        "belasan persen. Jangan baca angka ini sebagai bukti diskriminasi.")
    log("- Model TIDAK memakai personal_status / foreign_worker sebagai "
        "fitur, tapi fitur lain (mis. checking_status, employment, housing) "
        "bisa berkorelasi dengan kelompok — itu yang audit ini periksa.")
    log("- Fraud (ULB) dan Lending Club tidak diaudit: tidak ada atribut "
        "sensitif pada kolom yang dipakai (V1–V28 anonim; LC hanya kolom kunci).")
    log("- Langkah berikut bila ketimpangan berlanjut: threshold per "
        "kelompok, reweighting, atau kumpulkan data lebih besar — semua "
        "butuh keputusan bisnis, bukan sekadar tuning.")
    (REPORTS / "week4_fairness.md").write_text("\n".join(lines) + "\n",
                                               encoding="utf-8")
    (REPORTS / "week4_metrics.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    log("\nTersimpan: reports/week4_fairness.md + reports/week4_metrics.json")


if __name__ == "__main__":
    main()
