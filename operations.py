"""Local canteen records and operational calculations."""
from pathlib import Path
import sqlite3

import pandas as pd

DATA_FILE = Path(__file__).parent / ".local_data" / "canteen.sqlite3"


def connection():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATA_FILE)
    db.execute("""CREATE TABLE IF NOT EXISTS meal_records (
        date TEXT NOT NULL, dish TEXT NOT NULL, prepared INTEGER NOT NULL,
        sold INTEGER NOT NULL, donated INTEGER NOT NULL, staff INTEGER NOT NULL,
        discarded INTEGER NOT NULL, PRIMARY KEY (date, dish))""")
    return db


def save_record(day, dish, prepared, sold, donated, staff, discarded):
    values = [prepared, sold, donated, staff, discarded]
    if not dish.strip() or any(int(v) != v or v < 0 for v in values):
        raise ValueError("Enter a dish and nonnegative whole portions.")
    if sum(values[1:]) > prepared:
        raise ValueError("Sold, donated, staff and discarded portions exceed preparation.")
    with connection() as db:
        db.execute("""INSERT INTO meal_records VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(date, dish) DO UPDATE SET prepared=excluded.prepared,
            sold=excluded.sold, donated=excluded.donated, staff=excluded.staff,
            discarded=excluded.discarded""",
            (str(day), dish.strip(), *map(int, values)))


def read_records():
    with connection() as db:
        frame = pd.read_sql_query("SELECT * FROM meal_records ORDER BY date, dish", db)
    if not frame.empty:
        frame["unclassified"] = (frame["prepared"] - frame[["sold", "donated", "staff", "discarded"]].sum(axis=1))
        frame["discard_rate"] = frame["discarded"].div(frame["prepared"].replace(0, float("nan")))
    return frame
