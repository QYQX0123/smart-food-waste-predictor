"""Forecast with a known event or holiday indicator."""
import numpy as np
import pandas as pd

from forecasting import features, load_sample, metrics, prepare_data, HOLDOUT_DAYS


def demo_events():
    data = load_sample()
    data["event"] = (np.arange(len(data)) % 21 == 0).astype(int)
    data["demand"] += data["event"] * 18
    return data


def event_data(frame):
    if "event" not in frame:
        raise ValueError("Include an event column with 0 or 1.")
    flags = pd.to_numeric(frame["event"], errors="coerce")
    if not flags.isin([0, 1]).all():
        raise ValueError("Event must be 0 or 1 for every row.")
    history = prepare_data(frame)
    dates = pd.to_datetime(frame["date"], format="%Y-%m-%d", errors="coerce")
    return history.merge(pd.DataFrame({"date": dates, "event": flags}), on="date", validate="one_to_one")


def event_predict(history, dates, temperatures, events):
    x = np.column_stack([features(history["date"], history["temperature"]), history["event"]])
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1
    x = (x - mean) / scale
    y = history["demand"].to_numpy(dtype=float)
    intercept = y.mean()
    weights = np.linalg.solve(x.T @ x + 10 * np.eye(x.shape[1]), x.T @ (y - intercept))
    future = np.column_stack([features(dates, temperatures), events])
    return np.maximum(0, intercept + ((future - mean) / scale) @ weights)


def event_evaluation(history):
    train, holdout = history.iloc[:-HOLDOUT_DAYS], history.iloc[-HOLDOUT_DAYS:]
    prediction = event_predict(train, holdout["date"], holdout["temperature"], holdout["event"])
    return metrics(holdout["demand"], prediction)
