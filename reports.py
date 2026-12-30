"""Build a downloadable weekly planning report."""
import pandas as pd


def weekly_summary(future):
    frame = future.copy()
    frame["week_start"] = frame["date"] - pd.to_timedelta(frame["date"].dt.dayofweek, unit="D")
    return frame.groupby("week_start", as_index=False)[["predicted_demand", "recommended_portions"]].sum().round(1)


def markdown_report(future, scores, method, buffer, temperature, source):
    weekly = weekly_summary(future)
    lines = ["# Food preparation report", "", f"Data source: {source}", f"Method: {method}",
             f"Buffer: {buffer}%", f"Scenario temperature: {temperature:.1f} °C", "",
             "## Weekly plan", "", "| Week starting | Forecast portions | Recommended portions |",
             "|---|---:|---:|"]
    for row in weekly.itertuples(index=False):
        lines.append(f"| {row.week_start:%Y-%m-%d} | {row.predicted_demand:.1f} | {row.recommended_portions:.0f} |")
    lines += ["", "## Holdout errors", "", "| Method | MAE | RMSE |", "|---|---:|---:|"]
    for name, score in scores.items():
        lines.append(f"| {name} | {score['MAE']:.2f} | {score['RMSE']:.2f} |")
    lines += ["", "Forecasts are estimates. Actual waste requires operational records."]
    return "\n".join(lines)
