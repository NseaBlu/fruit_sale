from datetime import datetime, timedelta
from typing import Dict, List

import numpy as np


def _build_daily_series(records: List[dict], lookback_days: int = 28) -> np.ndarray:
    today = datetime.now().date()
    start_day = today - timedelta(days=lookback_days - 1)
    daily_map = {start_day + timedelta(days=i): 0.0 for i in range(lookback_days)}

    for row in records:
        day = datetime.fromisoformat(row["sale_time"]).date()
        if day in daily_map:
            daily_map[day] += float(row["quantity"])

    return np.array(list(daily_map.values()), dtype=float)


def train_model(records: List[dict]) -> Dict[str, float]:
    series = _build_daily_series(records)
    if np.allclose(series.sum(), 0):
        return {"daily_avg": 1.0}

    last7 = series[-7:]
    weights = np.array([1, 1, 2, 2, 3, 4, 5], dtype=float)
    daily_avg = float(np.average(last7, weights=weights))
    return {"daily_avg": daily_avg}


def predict_next_week(records: List[dict], current_stock: float) -> Dict[str, float]:
    model = train_model(records)
    daily_avg = model["daily_avg"]

    predicted_total = daily_avg * 7
    safety_stock = daily_avg * 2
    recommended_stock = max(predicted_total + safety_stock - current_stock, 0.0)

    return {
        "predicted_total": round(predicted_total, 2),
        "safety_stock": round(safety_stock, 2),
        "recommended_stock": round(recommended_stock, 2),
    }
