"""Print reproducible holdout metrics for the synthetic sample."""
from forecasting import evaluate, load_sample

if __name__ == "__main__":
    _, scores = evaluate(load_sample())
    for name, values in scores.items():
        print(f"{name}: MAE={values['MAE']:.2f}, RMSE={values['RMSE']:.2f} portions")
