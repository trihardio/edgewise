"""US books that can own the same thing, netted: engines A and B (leveraged funds), and the three closed-end fund books. Cost per fund as their own tests charged."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent / "data"
for nm, bk in (("leveraged funds", ["engine_a", "engine_b"]), ("closed-end funds", ["discount_snapback", "snapback_shield", "winter_shield"]), ("all five", ["engine_a", "engine_b", "discount_snapback", "snapback_shield", "winter_shield"])):
    E = {b: pd.read_parquet(D / f"U_{b}.parquet") for b in bk}; a = max(e.day.min() for e in E.values()).replace(month=1, day=1); R = pd.DataFrame({b: pd.read_csv(D / f"UR_{b}.csv", index_col=0, parse_dates=True).iloc[:, 0] for b in bk})[a:].fillna(0); n = len(bk)
    e = pd.concat([x[x.day >= a] for x in E.values()]); own = (e.dw.abs() * e.rate).groupby(e.day).sum() / n; g = e.groupby(["day", "sym"]).agg(dw=("dw", "sum"), rate=("rate", "mean")); net = (g.dw.abs() * g.rate).groupby(level=0).sum() / n; y = (R.index[-1] - R.index[0]).days / 365.25; sv = (own - net).reindex(R.index).fillna(0); base = R.mean(axis=1); f = lambda r: (100 * ((1 + r).prod() ** (1 / y) - 1), r.mean() / r.std() * 252 ** .5)  # noqa
    print(f"{nm}: from {a.date()}, separate {f(base)[0]:.2f}%/yr sharpe {f(base)[1]:.3f}, cost {100 * own.sum() / y:.2f}%/yr, netting saves {100 * sv.sum() / y:.2f}%/yr -> {f(base + sv)[0]:.2f}%/yr sharpe {f(base + sv)[1]:.3f} | by year", (100 * sv.groupby(sv.index.year).sum()).round(2).to_dict(), "| corr", R.corr().round(2).iloc[0].tolist())
