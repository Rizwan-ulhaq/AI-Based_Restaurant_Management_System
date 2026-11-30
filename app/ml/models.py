"""Forecast models used by the admin Insights page.

The models are trained by train_models.py and stored in app/artifacts/:

  * Demand forecast - expected orders per dish for a given day
    (gradient boosting; a neural network is trained alongside it and the
    two are compared in metrics.json).
  * No-show estimate - the chance that a reservation will not turn up.
    A logistic regression and a neural network (MLP) are both trained,
    and the estimate shown is the average of the two.

Both fall back to a plain average-based estimate when an artifact is
missing, so the site runs the same before and after training.
"""
from __future__ import annotations

import json
from datetime import date as date_type
from pathlib import Path

import joblib
import pandas as pd

from .features import ITEM_POPULARITY, MENU_ITEMS, demand_features, noshow_features

ARTIFACT_DIR = Path(__file__).resolve().parent.parent / "artifacts"


def _load(name: str):
    path = ARTIFACT_DIR / name
    return joblib.load(path) if path.exists() else None


def load_metrics() -> dict:
    path = ARTIFACT_DIR / "metrics.json"
    if path.exists():
        return json.loads(path.read_text())
    return {}


class DemandForecaster:
    """Expected orders per dish for a given date."""

    def __init__(self) -> None:
        self.model = _load("demand_forecaster.pkl")

    def forecast(self, day: date_type) -> list[dict]:
        rows = []
        for idx, item in enumerate(MENU_ITEMS):
            X = demand_features(pd.Series([pd.Timestamp(day)]), idx)
            if self.model is not None:
                qty = float(self.model.predict(X)[0])
            else:
                qty = float(ITEM_POPULARITY[idx]
                            * (1.45 if day.weekday() >= 5 else 1.0))
            rows.append({"item": item, "predicted_orders": max(0, round(qty))})
        rows.sort(key=lambda r: r["predicted_orders"], reverse=True)
        return rows


class NoShowEstimator:
    """Chance (0-1) that a reservation will not turn up.

    Averages the logistic regression and the neural network when both
    artifacts are available.
    """

    def __init__(self) -> None:
        self.model = _load("noshow_predictor.pkl")
        self.network = _load("nn_noshow_predictor.pkl")

    def estimate(self, *, party_size: int, lead_time_hours: float, hour: int,
                 is_weekend: int, previous_no_shows: int = 0,
                 previous_visits: int = 0, confirmed_by_phone: int = 0) -> float:
        row = pd.DataFrame([{
            "party_size": party_size,
            "lead_time_hours": lead_time_hours,
            "hour": hour,
            "is_weekend": is_weekend,
            "previous_no_shows": previous_no_shows,
            "previous_visits": previous_visits,
            "confirmed_by_phone": confirmed_by_phone,
        }])
        X = noshow_features(row)
        probs = []
        if self.model is not None:
            probs.append(float(self.model.predict_proba(X)[0][1]))
        if self.network is not None:
            probs.append(float(self.network.predict_proba(X)[0][1]))
        if probs:
            return sum(probs) / len(probs)
        # Fallback: a plain reading of the same risk factors.
        risk = 0.12
        risk += 0.05 * previous_no_shows
        risk -= 0.02 * previous_visits
        risk += 0.04 if party_size >= 6 else 0.0
        risk += 0.03 if is_weekend else 0.0
        return max(0.01, min(0.95, risk))


forecaster = DemandForecaster()
noshow = NoShowEstimator()
