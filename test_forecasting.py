import unittest
from datetime import timedelta

import numpy as np
import pandas as pd

from forecasting import (evaluate, forecast, load_sample, preparation, prepare_data,
                         scenario, weekday_baseline)
from generate_sample import generate


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.data = prepare_data(generate())

    def test_sample_is_reproducible(self):
        pd.testing.assert_frame_equal(self.data, load_sample())

    def test_rejects_invalid_rows(self):
        broken = self.data.copy()
        broken.loc[0, "demand"] = -1
        with self.assertRaises(ValueError):
            prepare_data(broken)
        broken = self.data.copy()
        broken.loc[1, "date"] = broken.loc[0, "date"]
        with self.assertRaises(ValueError):
            prepare_data(broken)
        with self.assertRaises(ValueError):
            prepare_data(self.data.head(10))
        with self.assertRaises(ValueError):
            prepare_data(self.data.drop(columns="temperature"))

    def test_holdout_targets_do_not_enter_predictions(self):
        original, _ = evaluate(self.data)
        changed = self.data.copy()
        changed.loc[changed.index[-28:], "demand"] += 10000
        revised, _ = evaluate(changed)
        for method in ("Ridge", "Weekday average"):
            np.testing.assert_allclose(original[method], revised[method])

    def test_forecast_and_buffer(self):
        date = self.data["date"].max() + timedelta(days=1)
        for method in ("Ridge", "Weekday average"):
            prediction = forecast(self.data, [date], [20], method)
            self.assertEqual(len(prediction), 1)
            self.assertTrue(np.all(prediction >= 0))
        np.testing.assert_array_equal(preparation(np.array([100, 0]), 5), [105, 0])
        result = scenario([100, 100], [90, 110], 0)
        self.assertEqual(result["shortage"].sum(), 10)
        self.assertEqual(result["surplus"].sum(), 10)
        with self.assertRaises(ValueError):
            preparation([1], 31)

    def test_baseline_uses_matching_weekday(self):
        train = self.data.iloc[:28]
        date = train.iloc[-1]["date"] + timedelta(days=7)
        result = weekday_baseline(train, [date])[0]
        self.assertAlmostEqual(result, train.loc[train.date.dt.dayofweek == date.dayofweek, "demand"].mean())


if __name__ == "__main__":
    unittest.main()
