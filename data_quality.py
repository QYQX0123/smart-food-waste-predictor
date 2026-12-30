"""Describe coverage and unusual observations in validated daily data."""

def quality_summary(data):
    span = (data["date"].max() - data["date"].min()).days + 1
    missing_days = span - len(data)
    q1, q3 = data["demand"].quantile([0.25, 0.75])
    spread = q3 - q1
    flagged = data[(data["demand"] < q1 - 1.5 * spread) |
                   (data["demand"] > q3 + 1.5 * spread)].copy()
    gaps = data["date"].diff().dt.days
    return {"missing_days": int(missing_days), "zero_demand": int((data["demand"] == 0).sum()),
            "gap_end_dates": data.loc[gaps > 1, ["date"]].assign(gap_days=gaps[gaps > 1].astype(int) - 1),
            "outliers": flagged}
