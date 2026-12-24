"""One row per stock-day from the raw minute bars in min3 (k = minute since midnight New York, negative = evening before). -> data/m.parquet"""
import duckdb, numpy as np, pandas as pd, glob, os
from pathlib import Path
W = Path(__file__).parent / "data"; M = Path(__file__).resolve().parents[1] / "ndx_earnings/data/min3"; out = []
c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2")
for f in sorted(glob.glob(str(M / "*.parquet"))):
    x = c.execute(f"""select s, t::int t, count(distinct k) filter (k between 0 and 564) npre, arg_max(open,k) filter (k between 0 and 564) p924, max(k) filter (k between 0 and 564) k924,
      arg_min(open,k) filter (k between 570 and 959) o1, min(k) filter (k between 570 and 959) ko, arg_max(open,k) filter (k between 566 and 569) p929,
      arg_min(open,k) filter (k between 571 and 590) p931, min(k) filter (k between 571 and 590) k931, arg_min(open,k) filter (k between 575 and 599) p935, arg_min(open,k) filter (k between 600 and 659) p1000,
      arg_max(open,k) filter (k between 950 and 959) p1559, arg_min(open,k) filter (k between 960 and 962) p1600, arg_max(open,k) filter (k<0) peve, count(distinct k) filter (k<0) neve from '{f}' group by 1,2""").df()
    x["f"] = os.path.basename(f)[:7]; out.append(x)
X = pd.concat(out); X["s"] = X.s.astype(str); X.to_parquet(W / "m.parquet"); print(len(X), "stock-days", X.f.nunique(), "months; duplicates", X.duplicated(["s", "t"]).sum())
z = np.load(W / "base.npz"); sym = z["sym"]; print("tickers in minutes found in the panel", np.isin(X.s.unique(), sym).mean(), "ticker used by two issuers:", pd.Series(sym[sym != ""]).duplicated().sum())
ix = {s: i for i, s in enumerate(sym) if s}; X["i"] = X.s.map(ix); y = X.dropna(subset=["i"]).copy(); y["i"] = y.i.astype(int); y["P"] = z["P"][y.t, y.i]; y["O"] = y.P * (1 + z["O"][y.t, y.i])
r = np.log(y.p1600 / y.P); yy = z["days"][y.t].astype("datetime64[Y]").astype(int) + 1970; y["yr"] = yy
print("close bar 16:00 against panel close: by year median abs, share over 1%, share over 20%"); print(pd.DataFrame(dict(y=yy, a=r.abs(), b=r.abs() > .01, c=r.abs() > .2, n=r.notna())).groupby("y").agg(a=("a", "median"), b=("b", "mean"), c=("c", "mean"), n=("n", "mean")).round(4).to_string())
r = np.log(y.o1 / y.O); print("first bar against panel open"); print(pd.DataFrame(dict(y=yy, a=r.abs(), b=r.abs() > .01, c=r.abs() > .2, late=y.ko > 570, none=y.o1.isna())).groupby("y").agg(a=("a", "median"), b=("b", "mean"), c=("c", "mean"), late=("late", "mean"), none=("none", "mean")).round(4).to_string())
