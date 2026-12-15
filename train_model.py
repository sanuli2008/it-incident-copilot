"""
Step 2 - Train the SLA breach prediction model.

Reads data/alerts.csv, compares a baseline (Logistic Regression) with XGBoost,
saves the best model to models/breach_model.joblib and charts to images/.
Run:  python train_model.py
"""

import os
import json
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files without opening windows
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, average_precision_score, f1_score,
                             classification_report, ConfusionMatrixDisplay)
from xgboost import XGBClassifier

CATEGORICAL = ["environment", "service", "alert_type", "severity", "priority"]
NUMERIC = ["metric_value", "business_hours", "prior_alerts_24h",
           "open_tickets_queue", "sla_minutes", "hour", "weekday"]
TARGET = "sla_breached"
# NOTE: time_to_resolve_min is deliberately NOT a feature. It is only known
# after the incident is closed, so using it would be data leakage.


def load_data(path="data/alerts.csv"):
    df = pd.read_csv(path, parse_dates=["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    df["weekday"] = df["timestamp"].dt.weekday
    return df


def build_pipeline(model):
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC),
    ])
    return Pipeline([("prep", pre), ("model", model)])


def evaluate(name, pipe, X_test, y_test):
    proba = pipe.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    scores = {
        "model": name,
        "roc_auc": round(roc_auc_score(y_test, proba), 3),
        "pr_auc": round(average_precision_score(y_test, proba), 3),
        "f1": round(f1_score(y_test, pred), 3),
    }
    print(f"\n=== {name} ===")
    print(scores)
    print(classification_report(y_test, pred, target_names=["On time", "Breached"]))
    return scores


def main():
    os.makedirs("models", exist_ok=True)
    os.makedirs("images", exist_ok=True)

    df = load_data()
    X, y = df[CATEGORICAL + NUMERIC], df[TARGET]
    print(f"Rows: {len(df)} | Breach rate: {y.mean():.1%}")

    # Stratify so train and test have the same breach rate
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    imbalance = (y_train == 0).sum() / (y_train == 1).sum()
    models = {
        "Logistic Regression (baseline)": LogisticRegression(
            max_iter=1000, class_weight="balanced"),
        "XGBoost": XGBClassifier(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.9, colsample_bytree=0.9,
            scale_pos_weight=imbalance, eval_metric="logloss", random_state=42),
    }

    results, fitted = [], {}
    for name, model in models.items():
        pipe = build_pipeline(model).fit(X_train, y_train)
        fitted[name] = pipe
        results.append(evaluate(name, pipe, X_test, y_test))

    results_df = pd.DataFrame(results)
    print("\nModel comparison:\n", results_df.to_string(index=False))
    results_df.to_csv("images/model_comparison.csv", index=False)

    # Pick the best model by PR-AUC (better than accuracy for imbalanced data)
    best_name = results_df.sort_values("pr_auc", ascending=False).iloc[0]["model"]
    best = fitted[best_name]
    joblib.dump(best, "models/breach_model.joblib")
    with open("models/model_info.json", "w") as f:
        json.dump({"best_model": best_name, "features": CATEGORICAL + NUMERIC,
                   "results": results}, f, indent=2)
    print(f"\nSaved best model: {best_name} -> models/breach_model.joblib")

    # Chart 1: confusion matrix
    ConfusionMatrixDisplay.from_estimator(
        best, X_test, y_test, display_labels=["On time", "Breached"], cmap="Blues")
    plt.title(f"Confusion matrix - {best_name}")
    plt.tight_layout()
    plt.savefig("images/confusion_matrix.png", dpi=150)
    plt.close()

    # Chart 2: top feature importances (XGBoost)
    xgb_pipe = fitted["XGBoost"]
    names = xgb_pipe.named_steps["prep"].get_feature_names_out()
    imp = pd.Series(xgb_pipe.named_steps["model"].feature_importances_, index=names)
    imp.index = imp.index.str.replace("cat__", "").str.replace("num__", "")
    imp.sort_values().tail(12).plot(kind="barh", figsize=(8, 5), color="#4C72B0")
    plt.title("Top features driving SLA breach risk (XGBoost)")
    plt.tight_layout()
    plt.savefig("images/feature_importance.png", dpi=150)
    plt.close()
    print("Saved charts to images/")


if __name__ == "__main__":
    main()
