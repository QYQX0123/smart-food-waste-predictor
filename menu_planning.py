"""Forecast each menu item using its own daily history."""
import numpy as np
import pandas as pd

from forecasting import forecast, load_sample, preparation, prepare_data


def demo_menu():
    base = load_sample()
    share = 0.45 + 0.06 * np.sin(base["date"].dt.dayofweek * 2 * np.pi / 7)
    first = np.rint(base["demand"] * share).astype(int)
    second = np.rint((base["demand"] - first) * 0.6).astype(int)
    frames = []
    for name, demand in (("Chicken rice", first), ("Noodles", second),
                         ("Vegetable rice", base["demand"] - first - second)):
        part = base.copy()
        part["dish"], part["demand"] = name, demand
        frames.append(part)
    return pd.concat(frames, ignore_index=True)


def forecast_menu(frame, dates, temperature, method, buffer):
    if "dish" not in frame or frame["dish"].isna().any():
        raise ValueError("Include a dish name for every row.")
    parts = []
    for dish, group in frame.groupby("dish"):
        if not str(dish).strip():
            raise ValueError("Dish names cannot be empty.")
        history = prepare_data(group)
        if pd.Timestamp(dates[0]) <= history["date"].max():
            raise ValueError("Forecast dates must follow the latest record for every dish.")
        predicted = forecast(history, dates, [temperature] * len(dates), method)
        parts.append(pd.DataFrame({"date": dates, "dish": str(dish),
                                   "predicted_demand": predicted.round(1),
                                   "recommended_portions": preparation(predicted, buffer)}))
    if not parts:
        raise ValueError("No dishes found.")
    return pd.concat(parts, ignore_index=True)
