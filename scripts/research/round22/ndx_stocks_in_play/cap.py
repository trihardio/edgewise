"""How much money fits in the opening auction of the day book's candidates (largest print of the first 4 seconds), and how the names look."""
import pandas as pd
from pathlib import Path
o = pd.read_parquet(Path(__file__).resolve().parent / "data/auction4.parquet"); v = (o["xs"] * o["x"]).dropna(); print("opening print, dollars: 10%", int(v.quantile(.1)), "25%", int(v.quantile(.25)), "median", int(v.median())); print("orders of $5,000 above 5% of the print:", round((5000 / v > .05).mean(), 2)); r = (o.side * (o.fr - 1)).abs() * 1e4; print("bar's open against the auction, median bps", round(r.median(), 1), "90%", round(r.quantile(.9), 1))
