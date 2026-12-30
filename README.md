# Food Demand and Waste Planner

An interactive prototype for exploring how a canteen could plan daily meal preparation. It forecasts demand, compares two methods and shows the trade-off between surplus and unmet demand.

**The included dataset is synthetic.** The project demonstrates an analytical workflow. It has not measured food waste or been evaluated in a real kitchen.

## Features

- Explore historical demand and temperature data.
- Upload a CSV with one row per day.
- Compare ridge regression with a weekday average baseline on a chronological holdout.
- Generate a preparation plan using a chosen forecast period, temperature scenario and buffer.
- Review simulated surplus and shortage, and download the plan as CSV.
- Switch between English and Chinese.

## Canteen operations

Open the sections below the main dashboard to use the additional tools.

- **Meal operations** saves prepared, sold, donated, staff and discarded portions by date and dish. Records are stored locally in `.local_data/canteen.sqlite3`. Unclassified portions remain visible until their destination is recorded.
- **Multi dish forecasting** generates a separate plan for each dish. Upload a CSV with `date,dish,demand,temperature`, with at least 56 rows per dish, or use the synthetic menu.
- **Cost and waste comparison** estimates surplus costs and shortage penalties for the selected method and the weekday baseline.
- **Holiday and event forecasting** accepts an `event` column with 0 for ordinary days and 1 for event days. Select future event dates to include their effect in the forecast.
- **Forecast uncertainty** displays an empirical range based on absolute errors in the holdout. Future coverage may differ.
- **Weekly report** exports a weekly CSV and a Markdown report with planning assumptions and holdout errors.
- **Management dashboard** summarises saved meal records and recorded discard costs.
- **Kitchen capacity limits** caps daily preparation at a chosen capacity and shows the remaining forecast gap.
- **Data quality** flags missing dates, zero demand and unusual values using the interquartile range.

The menu and event demonstrations use synthetic data. Cost comparisons and forecast ranges are estimates. Review records and assumptions before making operational decisions.

## Run locally

Use Python 3.10 or newer. In PowerShell, open the project directory and run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the address shown in the terminal. Stop the app with Ctrl+C.

## Try the demo

1. Keep Demo selected to explore the synthetic daily data.
2. Choose a forecasting method, preparation buffer and forecast start date in the sidebar.
3. Open Preparation plan to view and download the recommendations.
4. Open Model evaluation to compare forecast errors and simulated surplus and shortage.

The demo covers 210 days beginning in January 2025. The default forecast starts after the last sample date. The temperature setting is a scenario applied to every forecast day.

## Use your own data

Upload a CSV with these columns.

The root file `sample.csv` is a ready-to-upload synthetic example with 210 daily rows. It also includes an `event` column for the holiday and event forecasting section. Select CSV in the sidebar and upload it to explore the main dashboard.

| Column | Meaning |
|---|---|
| `date` | Date in YYYY-MM-DD format, unique per row |
| `demand` | Nonnegative number of portions requested |
| `temperature` | Daily temperature in degrees Celsius |

Provide 56 to 5,000 rows. Missing dates are allowed. If you only have sales figures, unmet demand may be hidden by stockouts. Interpret forecasts accordingly.

## Method

Ridge regression uses weekday indicators, annual seasonal terms, a time trend and temperature. Features are standardised using training data. The baseline averages up to four recent observations for the matching weekday within the last 28 training rows.

Evaluation holds out the last 28 rows and trains on earlier rows. It uses observed temperatures for the holdout, which may be more accurate than temperatures available when making a real forecast. The app refits the chosen method on all available history for future predictions.

Preparation is the forecast multiplied by one plus the selected buffer, rounded up. The historical scenario calculates positive differences between preparation and demand as surplus, and the reverse as shortage. These figures are proxies for planning decisions. Actual waste depends on operations, reuse and other factors.

### Reproducible demo results

On the included synthetic data, the final 28 rows give the following errors in portions.

| Method | MAE | RMSE |
|---|---:|---:|
| Ridge | 5.27 | 6.65 |
| Weekday average | 6.07 | 7.23 |

These results apply to this synthetic example. They do not establish performance in a real canteen. The example was generated with weekday and temperature effects, which can favour the regression model.

## Reproduce and check

```powershell
.\.venv\Scripts\python.exe generate_sample.py
.\.venv\Scripts\python.exe evaluate_sample.py
.\.venv\Scripts\python.exe -m unittest -v
```

The sample generator uses a fixed random seed. Tests cover data validation, holdout separation, baseline calculations, preparation scenarios and the dashboard.

## Project files

- `app.py` contains the Streamlit dashboard.
- `forecasting.py` contains validation, regression, evaluation and planning logic.
- `generate_sample.py` creates the synthetic CSV.
- `data/synthetic_daily.csv` contains the included demo data.
- `evaluate_sample.py` prints the holdout metrics.
- `test_forecasting.py` and `test_app.py` contain automated checks.

## Next steps

Validate the approach with real demand records and kitchen staff. Evaluate weather forecasts and holidays, monitor errors over multiple time windows, and measure actual waste and shortages before claiming operational savings.
