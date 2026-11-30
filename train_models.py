"""Train the forecast models and write the artifacts to app/artifacts/.

Trains a gradient boosting regressor for daily demand per dish and a
logistic regression for reservation no-shows, each checked on held-out
data against a neural network. Metrics are written to metrics.json.

Run:  python train_models.py
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.ml.features import (make_sample_demand, make_sample_reservations,
                            noshow_features)

ARTIFACT_DIR = Path(__file__).parent / "app" / "artifacts"
DEMAND_COLS = ["dayofweek", "is_weekend", "day", "month",
               "item_index", "item_popularity"]


def train_demand(df) -> dict:
    X, y = df[DEMAND_COLS], df["orders"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42)

    model = GradientBoostingRegressor(random_state=42)
    model.fit(X_tr, y_tr)
    joblib.dump(model, ARTIFACT_DIR / "demand_forecaster.pkl")

    nn = make_pipeline(
        StandardScaler(),
        MLPRegressor(hidden_layer_sizes=(128, 64), max_iter=600,
                     early_stopping=True, random_state=42))
    nn.fit(X_tr, y_tr)
    joblib.dump(nn, ARTIFACT_DIR / "nn_demand_forecaster.pkl")

    return {
        "gradient_boosting_mae": round(
            float(mean_absolute_error(y_te, model.predict(X_te))), 3),
        "neural_network_mae": round(
            float(mean_absolute_error(y_te, nn.predict(X_te))), 3),
        "training_rows": int(len(df)),
    }


def train_noshow(df) -> dict:
    X, y = noshow_features(df), df["no_show"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_tr, y_tr)
    joblib.dump(model, ARTIFACT_DIR / "noshow_predictor.pkl")

    nn = make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=600,
                      early_stopping=True, random_state=42))
    nn.fit(X_tr, y_tr)
    joblib.dump(nn, ARTIFACT_DIR / "nn_noshow_predictor.pkl")

    return {
        "logistic_regression_auc": round(
            float(roc_auc_score(y_te, model.predict_proba(X_te)[:, 1])), 3),
        "neural_network_auc": round(
            float(roc_auc_score(y_te, nn.predict_proba(X_te)[:, 1])), 3),
        "training_rows": int(len(df)),
    }


def main() -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    metrics = {
        "demand_forecast": train_demand(make_sample_demand()),
        "noshow_estimate": train_noshow(make_sample_reservations()),
    }
    (ARTIFACT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
    print(f"Artifacts saved to {ARTIFACT_DIR}")


if __name__ == "__main__":
    main()
