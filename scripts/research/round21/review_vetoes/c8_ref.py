"""Is the unchanged coin book of the lab the book that is on paper? And the gain without its best year."""
import pandas as pd, numpy as np
from pathlib import Path
from c1_util import st, tt
H = Path(__file__).resolve().parent; RS = H.parents[1]; rd = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
for b, p in (("flow", "round19/flowbook/returns_flow_v2.csv"), ("picker", "round19/ml_crypto/returns_ml_picker_average_gross1.csv"), ("lean", "round20/review_insider_crypto/returns_big_money_lean_average_rebuilt.csv")):
    r = rd(RS / p); r.index = r.index.tz_localize(None); f = pd.read_parquet(H.parent / f"vetoes/data/coinf_{b}.parquet"); base = f[[c for c in f if c.startswith("base")][0]]; m = rd(H / f"data/my_{b}_picks.csv")
    if b == "lean": r.index = r.index - pd.Timedelta(days=1)
    j = pd.concat([base, r], axis=1, sort=True).dropna()["2024":]; print(b, "base", st(j.iloc[:, 0]), "| book on file", st(j.iloc[:, 1]), "to", j.index[-1].date(), "corr", round(j.corr().iloc[0, 1], 3))
    d = (m - base).dropna()["2024":]; print("   gain by year", {y: round(float(100 * g.sum()), 1) for y, g in d.groupby(d.index.year)}, "t", tt(d), "without 2026 t", tt(d[:"2025"]))
