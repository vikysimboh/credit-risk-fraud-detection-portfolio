"""
02_modelling.py — Minggu 3: Credit scoring + fraud detection
Analisis Risiko Kredit & Deteksi Fraud Perbankan (portofolio Viky)

Menjalankan:
    /tmp/portfolio-venv/bin/python notebooks/02_modelling.py
    (atau python notebooks/02_modelling.py bila scikit-learn terpasang)

Yang dilakukan:
  1. Deduplikasi fraud UNTUK PEMODELAN SAJA:
     - tabel mentah `creditcard_fraud` TIDAK diubah (284.807 baris / 492 fraud tetap)
     - tabel baru `creditcard_fraud_dedup` = SELECT DISTINCT * (283.726 baris / 473 fraud)
     - split train/test dilakukan SETELAH dedup, supaya baris ganda tidak
       bocor ke train dan test sekaligus.
  2. German Credit — credit scoring, 3 model (Logistic Regression,
     Random Forest, HistGradientBoosting) + analisis cut-off dengan
     cost matrix UCI: FN (Bad dikira Good) = 5, FP (Good dikira Bad) = 1.
     Atribut sensitif `personal_status` dan `foreign_worker` TIDAK dipakai
     sebagai fitur (hanya untuk uji fairness Minggu 4).
  3. Credit Card Fraud ULB (dedup) — 3 model yang sama; metrik utama
     PR-AUC karena fraud hanya 0,167%. Simulasi kapasitas alert per hari.
  4. Lending Club (resolved saja: Fully Paid vs Charged Off/Default) —
     sampel stratified 200.000 baris dari 1.345.350 resolved, 2 model
     (Logistic + HistGradientBoosting) sebagai validasi skala besar.
  5. Tulis reports/week3_modelling.md + reports/week3_metrics.json.

Semua split stratified, random_state=42, hasil dapat direproduksi.
"""
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "data" / "clean" / "portfolio.db"
REPORTS = BASE / "reports"
RANDOM_STATE = 42

lines = []
metrics = {}


def log(msg: str = "") -> None:
    print(msg)
    lines.append(msg)


def evaluate(name, y_true, y_proba, threshold=0.5):
    y_pred = (y_proba >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {
        "model": name,
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_proba)), 4),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
        "cost_5_1": int(5 * fn + 1 * fp),
        "n_test": int(len(y_true)),
        "n_positive_test": int(y_true.sum()),
    }


def cutoff_sweep(y_true, y_proba, cost_fn=5, cost_fp=1):
    rows = []
    for t in np.arange(0.05, 0.96, 0.05):
        y_pred = (y_proba >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        rows.append({
            "threshold": round(float(t), 2),
            "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
            "fp": int(fp), "fn": int(fn), "tp": int(tp),
            "cost": int(cost_fn * fn + cost_fp * fp),
        })
    return rows


# ---------------------------------------------------------------- dedup fraud
def make_dedup_table(con):
    raw_n, raw_fraud = con.execute(
        "SELECT COUNT(*), SUM(Class) FROM creditcard_fraud").fetchone()
    con.execute("DROP TABLE IF EXISTS creditcard_fraud_dedup")
    con.execute(
        "CREATE TABLE creditcard_fraud_dedup AS SELECT DISTINCT * FROM creditcard_fraud")
    ded_n, ded_fraud = con.execute(
        "SELECT COUNT(*), SUM(Class) FROM creditcard_fraud_dedup").fetchone()
    con.commit()
    log("## 0. Deduplikasi fraud untuk pemodelan")
    log(f"- Tabel mentah `creditcard_fraud` TIDAK diubah: {raw_n:,} baris, "
        f"{raw_fraud:,} fraud ({raw_fraud / raw_n * 100:.3f}%).")
    log(f"- Tabel baru `creditcard_fraud_dedup`: {ded_n:,} baris, "
        f"{ded_fraud:,} fraud ({ded_fraud / ded_n * 100:.3f}%).")
    log(f"- Dihapus untuk pemodelan: {raw_n - ded_n:,} baris duplikat penuh "
        f"({raw_fraud - ded_fraud:,} di antaranya fraud).")
    return ded_n, ded_fraud


# ---------------------------------------------------------------- German
def german(con):
    log("\n## 1. German Credit — credit scoring (3 model)")
    df = pd.read_sql('SELECT * FROM german_credit', con)
    log(f"- Data: {len(df):,} baris; default {int(df['default'].sum()):,} "
        f"({df['default'].mean() * 100:.1f}%). Split stratified 80/20.")
    num = ["duration", "credit_amount", "installment_commitment",
           "residence_since", "age", "existing_credits", "num_dependents"]
    cat = ["checking_status", "credit_history", "purpose", "savings_status",
           "employment", "other_parties", "property_magnitude",
           "other_payment_plans", "housing", "job", "own_telephone"]
    log("- Fitur sensitif `personal_status` & `foreign_worker` TIDAK dipakai "
        "(fairness, Minggu 4). `class` tidak dipakai (itu sumber label).")
    X = df[num + cat]
    y = df["default"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    pre = ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, class_weight="balanced_subsample",
            n_jobs=-1, random_state=RANDOM_STATE),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.06, class_weight="balanced",
            random_state=RANDOM_STATE),
    }
    results, probas = {}, {}
    for name, model in models.items():
        pipe = Pipeline([("pre", pre), ("model", model)])
        pipe.fit(X_train, y_train)
        proba = pipe.predict_proba(X_test)[:, 1]
        probas[name] = proba
        results[name] = evaluate(name, y_test, proba)
        r = results[name]
        log(f"- {name}: ROC-AUC {r['roc_auc']}, PR-AUC {r['pr_auc']}, "
            f"akurasi {r['accuracy']}, precision {r['precision']}, "
            f"recall {r['recall']}, F1 {r['f1']}, "
            f"confusion TP {r['tp']} FP {r['fp']} FN {r['fn']} TN {r['tn']}, "
            f"cost (5:1) {r['cost_5_1']}.")
    best_name = max(results, key=lambda k: results[k]["roc_auc"])
    log(f"- Model terbaik (ROC-AUC): **{best_name}** "
        f"({results[best_name]['roc_auc']}).")
    sweep = cutoff_sweep(y_test, probas[best_name])
    best_cost = min(sweep, key=lambda r: r["cost"])
    # Youden J = recall + specificity - 1; specificity = TN / negatives
    n_neg = len(y_test) - int(y_test.sum())
    for r in sweep:
        spec = 1 - r["fp"] / max(1, n_neg)
        r["youden_j"] = round(float(r["recall"] + spec - 1), 4)
    youden = max(sweep, key=lambda r: r["youden_j"])
    log(f"- Cut-off biaya minimum (cost 5:1): threshold {best_cost['threshold']}, "
        f"cost {best_cost['cost']} (vs {results[best_name]['cost_5_1']} pada 0,50), "
        f"precision {best_cost['precision']}, recall {best_cost['recall']}, "
        f"TP {best_cost['tp']} FP {best_cost['fp']} FN {best_cost['fn']}.")
    log(f"- Cut-off Youden J maksimum: threshold {youden['threshold']} "
        f"(J {youden['youden_j']}, precision {youden['precision']}, "
        f"recall {youden['recall']}).")
    log("- Tabel cut-off lengkap ada di week3_metrics.json "
        "(german_cutoff_sweep).")
    metrics["german"] = {"results": results, "best_model": best_name,
                         "cutoff_sweep": sweep,
                         "best_cost_threshold": best_cost,
                         "best_youden_threshold": youden}
    return results, best_name


# ---------------------------------------------------------------- Fraud
def fraud(con):
    log("\n## 2. Credit Card Fraud ULB (dedup) — fraud detection (3 model)")
    df = pd.read_sql("SELECT * FROM creditcard_fraud_dedup", con)
    feats = [c for c in df.columns if c != "Class"]
    log(f"- Data (setelah dedup): {len(df):,} baris; fraud "
        f"{int(df['Class'].sum()):,} ({df['Class'].mean() * 100:.3f}%). "
        f"Split stratified 80/20 SETELAH dedup (anti-leakage).")
    log("- Metrik utama: PR-AUC (bukan akurasi — akurasi menipu pada "
        "fraud 0,167%).")
    X = df[feats]
    y = df["Class"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    pre = ColumnTransformer([("num", StandardScaler(), feats)])
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=150, class_weight="balanced_subsample",
            n_jobs=-1, random_state=RANDOM_STATE),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.06, class_weight="balanced",
            random_state=RANDOM_STATE),
    }
    results, probas = {}, {}
    for name, model in models.items():
        pipe = Pipeline([("pre", pre), ("model", model)])
        pipe.fit(X_train, y_train)
        proba = pipe.predict_proba(X_test)[:, 1]
        probas[name] = proba
        results[name] = evaluate(name, y_test, proba)
        r = results[name]
        log(f"- {name}: ROC-AUC {r['roc_auc']}, PR-AUC {r['pr_auc']}, "
            f"precision {r['precision']}, recall {r['recall']}, "
            f"F1 {r['f1']}, TP {r['tp']} FP {r['fp']} FN {r['fn']} TN {r['tn']}.")
    best_name = max(results, key=lambda k: results[k]["pr_auc"])
    log(f"- Model terbaik (PR-AUC): **{best_name}** "
        f"({results[best_name]['pr_auc']}).")
    # Simulasi kapasitas alert: test = 20% sampel acak dari 2 hari,
    # jadi proyeksi populasi penuh = alert_test / 0,20 / 2 hari.
    log("- Simulasi kapasitas alert (model terbaik, test set):")
    log("  Dataset mencakup 2 hari; test adalah 20% sampel acak, jadi "
        "alert/hari populasi = alert_test / 0,20 / 2.")
    sims = []
    for t in [0.1, 0.2, 0.3, 0.5, 0.7, 0.9]:
        y_pred = (probas[best_name] >= t).astype(int)
        alerts = int(y_pred.sum())
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        sims.append({"threshold": t, "alerts_test": alerts,
                     "precision": round(prec, 4), "recall": round(rec, 4),
                     "alerts_per_day_full": round(alerts / 0.20 / 2, 1)})
        log(f"  - threshold {t}: {alerts} alert di test "
            f"(precision {prec:.3f}, recall {rec:.3f}) → "
            f"~{alerts / 0.20 / 2:,.0f} alert/hari pada populasi penuh.")
    log("- Artinya: threshold rendah menangkap hampir semua fraud tapi "
        "membanjiri analis dengan alert; threshold 0,5 jauh lebih hemat "
        "dengan recall yang masih tinggi (lihat angka di atas).")
    metrics["fraud"] = {"results": results, "best_model": best_name,
                        "alert_simulation": sims}
    return results, best_name


# ---------------------------------------------------------------- Lending Club
def lending_club(con):
    log("\n## 3. Lending Club — validasi skala besar (2 model, sampel 200rb)")
    df = pd.read_sql(
        "SELECT * FROM lending_club_key WHERE loan_status IN "
        "('Fully Paid', 'Charged Off', 'Default')", con)
    df["default"] = df["loan_status"].isin(["Charged Off", "Default"]).astype(int)
    log(f"- Pinjaman resolved: {len(df):,} baris; default "
        f"{int(df['default'].sum()):,} ({df['default'].mean() * 100:.2f}%). "
        f"Current / Late / Grace dikeluarkan (label belum final).")
    # Fitur: tanpa sub_grade (redundan dengan grade), tanpa funded_amnt
    # (duplikat loan_amnt), tanpa issue_d, tanpa kolom pasca-pinjaman.
    df["term_months"] = df["term"].str.extract(r"(\d+)").astype(float)
    grade_map = {g: i + 1 for i, g in enumerate("ABCDEFG")}
    df["grade_num"] = df["grade"].map(grade_map)
    def _emp_years(v):
        if pd.isna(v):
            return np.nan
        v = str(v).strip()
        if v == "< 1 year":
            return 0.0
        if v == "10+ years":
            return 10.0
        if v == "n/a":
            return np.nan
        digits = "".join(ch for ch in v if ch.isdigit())
        return float(digits) if digits else np.nan
    df["emp_years"] = df["emp_length"].map(_emp_years)
    df["log_annual_inc"] = np.log1p(df["annual_inc"].clip(lower=0))
    num = ["loan_amnt", "term_months", "int_rate", "installment",
           "grade_num", "emp_years", "log_annual_inc", "dti",
           "delinq_2yrs", "revol_util", "total_acc", "fico_range_low"]
    cat = ["home_ownership", "verification_status", "purpose"]
    df = df.dropna(subset=num)
    log(f"- Setelah buang missing pada fitur: {len(df):,} baris "
        f"(emp_years kosong diisi median saat training).")
    sample, _ = train_test_split(df, train_size=200_000, stratify=df["default"],
                                 random_state=RANDOM_STATE)
    log(f"- Sampel stratified 200.000 baris untuk training (hemat waktu; "
        f"populasi penuh 1,35 juta). Default sampel "
        f"{sample['default'].mean() * 100:.2f}%.")
    X = sample[num + cat]
    y = sample["default"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    # Isi median emp_years dari train
    med = X_train["emp_years"].median()
    for d in (X_train, X_test):
        d["emp_years"] = d["emp_years"].fillna(med)
    pre = ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.06, class_weight="balanced",
            random_state=RANDOM_STATE),
    }
    results = {}
    for name, model in models.items():
        pipe = Pipeline([("pre", pre), ("model", model)])
        pipe.fit(X_train, y_train)
        proba = pipe.predict_proba(X_test)[:, 1]
        results[name] = evaluate(name, y_test, proba)
        r = results[name]
        log(f"- {name}: ROC-AUC {r['roc_auc']}, PR-AUC {r['pr_auc']}, "
            f"precision {r['precision']}, recall {r['recall']}, "
            f"F1 {r['f1']}, TP {r['tp']} FP {r['fp']} FN {r['fn']} TN {r['tn']}.")
    log("- Catatan: `grade` dan `int_rate` memang sudah merangkum risiko "
        "menurut Lending Club, jadi model ini memvalidasi pola, bukan "
        "menemukan sinyal baru yang tersembunyi.")
    metrics["lending_club"] = {"results": results,
                               "resolved_rows": int(len(df)),
                               "sample_rows": 200_000}
    return results


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    log("# Laporan Minggu 3 — Modelling")
    log("Dijalankan: notebooks/02_modelling.py (30 Nov 2026). "
        "Split stratified 80/20, random_state=42.")
    with sqlite3.connect(DB) as con:
        make_dedup_table(con)
        german(con)
        fraud(con)
        lending_club(con)
    log("\n## Catatan kejujuran")
    log("- Angka di atas dihitung dari `portfolio.db` Minggu 1 + tabel "
        "`creditcard_fraud_dedup` baru; bukan angka template dokumen awal.")
    log("- German: 1.000 baris itu kecil — selisih ROC-AUC antar model bisa "
        "jadi noise. Lending Club (sampel 200rb) adalah cek skala besarnya.")
    log("- Fraud: V1–V28 adalah PCA anonim, jadi interpretasi bisnis per "
        "fitur terbatas; yang bisa dipegang adalah Amount, Time, dan "
        "trade-off precision/recall di simulasi alert.")
    (REPORTS / "week3_modelling.md").write_text("\n".join(lines) + "\n",
                                                encoding="utf-8")
    (REPORTS / "week3_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8")
    log("\nTersimpan: reports/week3_modelling.md + reports/week3_metrics.json")


if __name__ == "__main__":
    main()
