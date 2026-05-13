from collections import Counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.tree import DecisionTreeClassifier

from config import Config

REASONS = {
    0: "Low demand period",
    1: "Peak hour demand",
}


def build_synthetic_dataset(samples: int = 2000):
    rng = np.random.default_rng(42)
    hours = rng.integers(0, 24, size=samples)
    days = rng.integers(0, 7, size=samples)
    active_rides = rng.integers(0, 250, size=samples)
    available_drivers = rng.integers(1, 80, size=samples)

    rush_hour = np.isin(hours, [7, 8, 9, 17, 18, 19]).astype(int)
    weekday_pressure = np.isin(days, [0, 1, 2, 3, 4]).astype(int)
    demand_gap = (active_rides > available_drivers * 2).astype(int)
    surge = ((rush_hour + weekday_pressure + demand_gap) >= 2).astype(int)

    x = np.column_stack([hours, days, active_rides, available_drivers])
    y = surge
    return x, y


def train_or_load_model():
    model_path = Path(Config.SURGE_MODEL_PATH)
    if model_path.exists():
        return joblib.load(model_path)

    x, y = build_synthetic_dataset()
    model = DecisionTreeClassifier(max_depth=6, random_state=42)
    model.fit(x, y)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model


_model = None


def get_model():
    global _model
    if _model is None:
        _model = train_or_load_model()
    return _model


def predict_surge(hour: int, day_of_week: int, active_rides: int, available_drivers: int):
    model = get_model()
    features = np.array([[hour, day_of_week, active_rides, available_drivers]])
    surge = int(model.predict(features)[0])
    reason = REASONS[surge]
    if surge:
        demand_ratio = active_rides / max(available_drivers, 1)
        multiplier = round(min(2.5, 1.2 + demand_ratio * 0.2), 1)
    else:
        multiplier = 1.0
    return {
        "surge": bool(surge),
        "multiplier": multiplier,
        "reason": reason,
    }
