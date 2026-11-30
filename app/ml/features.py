"""Feature engineering and sample data generation for the forecast models.

The same feature functions are used by the training script
(train_models.py) and by the live inference code (app/ml/models.py), so
training and serving stay in step.

The sample data generator builds a year of order history and a set of
past reservations with realistic weekly patterns, so the models can be
trained before real order history exists. Point the trainer at a real
export later and nothing else changes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# The dishes on the menu, in menu order.
MENU_ITEMS = [
    "Chicken Biryani", "Beef Pulao", "Chicken Roast", "Chicken Karahi",
    "Seekh Kebab (4 pcs)", "Chicken Tikka", "Malai Boti", "Zinger Burger",
    "Loaded Fries", "Chicken Wings (6 pcs)", "Gulab Jamun (4 pcs)",
    "Kulfi Falooda", "Mint Margarita", "Fresh Lime Soda",
]

# Average orders per day for each dish.
ITEM_POPULARITY = np.array(
    [92, 64, 48, 76, 58, 70, 52, 66, 44, 55, 30, 34, 28, 22], dtype=float
)


def demand_features(dates: pd.Series, item_index: int) -> pd.DataFrame:
    """Calendar and item features for the demand forecast."""
    d = pd.to_datetime(dates)
    dow = d.dt.dayofweek
    return pd.DataFrame({
        "dayofweek": dow,
        "is_weekend": (dow >= 5).astype(int),
        "day": d.dt.day,
        "month": d.dt.month,
        "item_index": item_index,
        "item_popularity": ITEM_POPULARITY[item_index],
    })


def make_sample_demand(days: int = 365, seed: int = 42) -> pd.DataFrame:
    """One year of daily orders per dish, with weekly seasonality."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=days, freq="D")
    rows = []
    for idx, item in enumerate(MENU_ITEMS):
        feats = demand_features(pd.Series(dates), idx)
        weekend_boost = 1.0 + 0.45 * feats["is_weekend"]
        trend = 1.0 + 0.0006 * np.arange(days)
        orders = rng.poisson(
            ITEM_POPULARITY[idx] * weekend_boost.to_numpy() * trend
        )
        rows.append(pd.DataFrame({
            "date": dates,
            "item": item,
            **feats,
            "orders": orders,
        }))
    return pd.concat(rows, ignore_index=True)


def noshow_features(df: pd.DataFrame) -> pd.DataFrame:
    """Features for the reservation no-show estimate."""
    return pd.DataFrame({
        "party_size": df["party_size"],
        "lead_time_hours": df["lead_time_hours"],
        "hour": df["hour"],
        "is_weekend": df["is_weekend"],
        "previous_no_shows": df["previous_no_shows"],
        "previous_visits": df["previous_visits"],
        "confirmed_by_phone": df["confirmed_by_phone"],
    })


def make_sample_reservations(n: int = 4000, seed: int = 7) -> pd.DataFrame:
    """Past reservations with a no-show pattern for the model to learn."""
    rng = np.random.default_rng(seed)
    party_size = rng.integers(1, 11, n)
    lead_time = np.round(rng.exponential(30, n), 1).clip(0.5, 240)
    hour = rng.integers(11, 23, n)
    is_weekend = rng.integers(0, 2, n)
    prev_no_shows = rng.poisson(0.4, n)
    prev_visits = rng.poisson(2.0, n)
    confirmed = rng.integers(0, 2, n)

    logit = (
        -1.9
        + 0.55 * prev_no_shows
        - 0.28 * prev_visits
        + 0.012 * lead_time
        + 0.10 * (party_size >= 6)
        - 0.85 * confirmed
        + 0.25 * is_weekend
    )
    p = 1 / (1 + np.exp(-logit))
    no_show = (rng.random(n) < p).astype(int)

    return pd.DataFrame({
        "party_size": party_size,
        "lead_time_hours": lead_time,
        "hour": hour,
        "is_weekend": is_weekend,
        "previous_no_shows": prev_no_shows,
        "previous_visits": prev_visits,
        "confirmed_by_phone": confirmed,
        "no_show": no_show,
    })
