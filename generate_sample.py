"""Generate deterministic synthetic data for demonstration, not real observations."""
from pathlib import Path

import numpy as np
import pandas as pd


def generate():
    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-01-01", periods=210, freq="D")
    day = dates.dayofyear.to_numpy()
    temperature = 17 + 8 * np.sin(2 * np.pi * (day - 100) / 365.25) + rng.normal(0, 2, len(dates))
    weekday_effect = np.array([12, 18, 15, 10, 4, -20, -30])[dates.dayofweek]
    demand = 115 + weekday_effect + 0.7 * temperature + 0.06 * np.arange(len(dates))
    demand += rng.normal(0, 7, len(dates))
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"),
                         "demand": np.maximum(0, np.rint(demand)).astype(int),
                         "temperature": np.round(temperature, 1)})


if __name__ == "__main__":
    output = Path(__file__).parent / "data" / "synthetic_daily.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    generate().to_csv(output, index=False)
    print(f"Created {output}")
