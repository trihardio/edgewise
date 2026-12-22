"""January pick for 2027 of Unlock Jump Short: the lab's 80 versions and its yearly choice (best Sharpe since 2020-10) on the
reviewer's corrected engine (review_shorts/unl.py), with 1-21 December 2026 added from flowbook/data (Binance coins only)."""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "review_shorts"))
import eng
import pandas as pd

F, OLD, TMP = HERE.parent / "flowbook/data", eng.P, Path(tempfile.mkdtemp())
b = pd.read_parquet(F / "dec_bars.parquet")
f = pd.read_parquet(F / "dec_fund.parquet").f
f = f.groupby([f.index.get_level_values(0), f.index.get_level_values(1).floor("D")]).sum().unstack(0)
days = pd.date_range("2026-12-01", "2026-12-21", tz="UTC")
for n in ("close", "high", "low", "qv", "fund"):
    new = (f if n == "fund" else b[n].unstack(0)).reindex(days).rename(columns=lambda s: f"binance:{s}")
    old = pd.read_parquet(OLD / f"{n}.parquet").astype(float)
    pd.concat([old, new.astype(float)]).to_parquet(TMP / f"{n}.parquet")
eng.P = TMP
old_hedge = eng.hedge()
H0 = eng.H
eng.H = TMP / "h"
(eng.H / "data").mkdir(parents=True)
new_hedge = eng.hedge()
eng.H = H0
print("hedge, largest change before December", float((new_hedge.alt[:"2026-11-29"] - old_hedge.alt[:"2026-11-29"]).abs().max()))
print("December: BTC {:.3f}, basket {:.3f}".format(*tuple(((1 + new_hedge[k]["2026-12-01":]).prod() - 1) for k in ("btc", "alt"))))
import unl

unl.hedge = lambda: new_hedge
from b2 import Gd

res = {g: unl.run(*g[:3], hedge_=g[3]) for g in Gd}
s = lambda x: x.mean() / x.std() * 365**0.5 if x.std() > 0 else -9
for end in ("2025-12-31", "2026-11-30", "2026-12-21"):
    top = pd.Series({g: s(r["2020-10-01":end]) for g, r in res.items()}).sort_values(ascending=False)
    print("data to", end, {str(k): round(float(v), 3) for k, v in top.head(5).items()})
for g in ((30, .2, 30, "alt"), top.index[0]):
    print(g, "2026-12: %.2f%%" % (100 * ((1 + res[g]["2026-12-01":]).prod() - 1)))
