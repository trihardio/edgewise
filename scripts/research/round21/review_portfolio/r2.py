"""The list books are spliced from another simulator's level. Same book, list on and off, inside that simulator."""
from panel import *
R = pd.read_parquet(H / "R.parquet"); d = R21 / "vetoes/data"
for a, l, b in (("flow", "flowlist", "flow2"), ("lean", "leanlist", "lean")):
    for f in (f"coinf_{a}.parquet", f"coin_{a}.parquet"):
        x = pd.read_parquet(d / f); c = [k for k in x.columns if "base" in k][:6]; x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize(); print(f, x.index[0], x.index[-1], c)
        q = pd.concat([R[l], R[b], x[c[0]].rename("base")], axis=1).dropna()["2024":END]; print(" list", stats(q[l]), "\n paper book", stats(q[b]), "\n same simulator, no list", stats(q.base), "\n corr", q.corr().round(3).to_numpy().tolist())
