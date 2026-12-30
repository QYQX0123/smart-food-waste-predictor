"""Daily meal demand forecasting and transparent preparation scenarios."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED = ("date", "demand", "temperature")
HOLDOUT_DAYS = 28
MIN_ROWS = 56
EPOCH = pd.Timestamp("2020-01-01")


def prepare_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate one row per day. Demand is portions requested, temperature is °C."""
    if not set(REQUIRED).issubset(frame.columns):
        raise ValueError("CSV must contain date, demand and temperature columns.")
    data = frame.loc[:, list(REQUIRED)].copy()
    if not MIN_ROWS <= len(data) <= 5000:
        raise ValueError(f"Provide between {MIN_ROWS} and 5,000 daily rows.")
    data["date"] = pd.to_datetime(data["date"], format="%Y-%m-%d", errors="coerce")
    for column in ("demand", "temperature"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data.isna().any().any() or not np.isfinite(data[["demand", "temperature"]].to_numpy()).all():
        raise ValueError("Dates and numeric values must be valid and finite.")
    if data["date"].duplicated().any():
        raise ValueError("Each date must appear only once.")
    if (data["demand"] < 0).any() or (data["demand"] > 1_000_000).any():
        raise ValueError("Demand must be between 0 and 1,000,000 portions.")
    if (data["temperature"].abs() > 65).any():
        raise ValueError("Temperature must be between -65 and 65 °C.")
    return data.sort_values("date").reset_index(drop=True)


def features(dates, temperatures):
    dates = pd.DatetimeIndex(dates)
    weekday = np.eye(7)[dates.dayofweek]
    season = 2 * np.pi * dates.dayofyear.to_numpy() / 365.25
    trend = (dates - EPOCH).days.to_numpy() / 365.25
    return np.column_stack([weekday, np.sin(season), np.cos(season),
                            trend, np.asarray(temperatures, dtype=float)])


@dataclass
class RidgeModel:
    mean: np.ndarray
    scale: np.ndarray
    weights: np.ndarray
    intercept: float

    def predict(self, dates, temperatures):
        x = (features(dates, temperatures) - self.mean) / self.scale
        return np.maximum(0, self.intercept + x @ self.weights)


def fit_ridge(train: pd.DataFrame, alpha=10.0) -> RidgeModel:
    if alpha <= 0:
        raise ValueError("Regularisation must be positive.")
    x = features(train["date"], train["temperature"])
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1
    x = (x - mean) / scale
    y = train["demand"].to_numpy(dtype=float)
    intercept = float(y.mean())
    weights = np.linalg.solve(x.T @ x + alpha * np.eye(x.shape[1]), x.T @ (y - intercept))
    return RidgeModel(mean, scale, weights, intercept)


def weekday_baseline(train: pd.DataFrame, dates):
    """Mean of up to four most recent observations for each weekday."""
    recent = train.tail(28)
    means = recent.groupby(recent["date"].dt.dayofweek)["demand"].tail(4)
    means = means.groupby(recent.loc[means.index, "date"].dt.dayofweek).mean().to_dict()
    fallback = float(recent["demand"].mean())
    return np.array([means.get(day, fallback) for day in pd.DatetimeIndex(dates).dayofweek])


def metrics(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    errors = actual - predicted
    return {"MAE": float(np.abs(errors).mean()), "RMSE": float(np.sqrt((errors ** 2).mean()))}


def evaluate(data: pd.DataFrame):
    train, validation = data.iloc[:-HOLDOUT_DAYS], data.iloc[-HOLDOUT_DAYS:].copy()
    model = fit_ridge(train)
    validation["Ridge"] = model.predict(validation["date"], validation["temperature"])
    validation["Weekday average"] = weekday_baseline(train, validation["date"])
    scores = {name: metrics(validation["demand"], validation[name])
              for name in ("Ridge", "Weekday average")}
    return validation, scores


def forecast(data, dates, temperatures, method):
    if method == "Ridge":
        return fit_ridge(data).predict(dates, temperatures)
    if method == "Weekday average":
        return weekday_baseline(data, dates)
    raise ValueError("Unknown forecasting method.")


def preparation(prediction, buffer_percent):
    if not 0 <= buffer_percent <= 30:
        raise ValueError("Buffer must be between 0 and 30 percent.")
    return np.ceil(np.maximum(0, prediction) * (1 + buffer_percent / 100)).astype(int)


def scenario(actual, prediction, buffer_percent):
    prepared = preparation(prediction, buffer_percent)
    actual = np.asarray(actual)
    return {"prepared": prepared, "surplus": np.maximum(prepared - actual, 0),
            "shortage": np.maximum(actual - prepared, 0)}


def load_sample():
    return prepare_data(pd.read_csv(Path(__file__).parent / "data" / "synthetic_daily.csv"))
