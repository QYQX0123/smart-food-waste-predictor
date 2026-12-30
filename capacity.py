"""Limit recommended preparation to available kitchen capacity."""
import numpy as np


def apply_capacity(future, daily_capacity):
    if daily_capacity < 0:
        raise ValueError("Capacity cannot be negative.")
    result = future.copy()
    result["capacity_limited"] = np.minimum(result["recommended_portions"], int(daily_capacity))
    result["forecast_gap"] = np.maximum(result["predicted_demand"] - result["capacity_limited"], 0).round(1)
    return result
