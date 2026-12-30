"""Empirical error bands based on chronological holdout residuals."""
import numpy as np


def error_band(prediction, actual_holdout, predicted_holdout, level):
    if not 0 < level < 1:
        raise ValueError("Coverage level must be between zero and one.")
    residuals = np.abs(np.asarray(actual_holdout) - np.asarray(predicted_holdout))
    if not len(residuals):
        raise ValueError("Holdout residuals are required.")
    radius = float(np.quantile(residuals, level))
    prediction = np.asarray(prediction)
    return np.maximum(0, prediction - radius), prediction + radius, radius
