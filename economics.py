"""Compare hypothetical preparation policies on the same holdout."""
from forecasting import scenario
import pandas as pd


def compare_costs(validation, buffer, portion_cost, shortage_cost, selected):
    if portion_cost < 0 or shortage_cost < 0:
        raise ValueError("Costs must be nonnegative.")
    rows = []
    for name in ("Weekday average", "Ridge"):
        result = scenario(validation["demand"], validation[name], buffer)
        surplus, shortage = float(result["surplus"].sum()), float(result["shortage"].sum())
        rows.append({"method": name, "surplus": surplus, "shortage": shortage,
                     "surplus_cost": surplus * portion_cost,
                     "shortage_cost": shortage * shortage_cost,
                     "estimated_cost": surplus * portion_cost + shortage * shortage_cost})
    table = pd.DataFrame(rows).set_index("method")
    difference = table.loc["Weekday average", "estimated_cost"] - table.loc[selected, "estimated_cost"]
    return table.reset_index(), float(difference)
