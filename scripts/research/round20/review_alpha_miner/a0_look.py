"""Where do the open-interest and long/short files exist? Coverage by rank and year, and whether 'has a file' predicts returns."""
import glob, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
R = "./"
E = R + "scripts/research/round19/review_ml_crypto/data/ext/"
fs = sorted(glob.glob(R + "data/cache/round11_positioning/binance_daily/*.parquet"))
x = pd.read_parquet(fs[0]); print(len(fs), "files; columns", list(x.columns), x.shape)
C, O, QV = (pd.read_parquet(E + k + ".parquet") for k in ("close", "open", "qv"))
M = QV.rolling(30, min_periods=20).median(); RK = M.where(C.notna()).rank(axis=1, ascending=False)
have = pd.DataFrame(False, C.index, C.columns)
for p in fs:
    s = os.path.basename(p)[:-8]
    if s not in have: print("not in perp panel", s); continue
    d = pd.read_parquet(p, columns=["day", "oiv_mean"]).dropna()
    have.loc[pd.to_datetime(d.day, utc=True).pipe(lambda i: i[i.isin(C.index)]), s] = True
have.to_parquet(R + "scripts/research/round20/review_alpha_miner/data/has_oi.parquet")
RET = (O.shift(-2) / O.shift(-1) - 1).clip(-.9, 3)
F14 = (O.shift(-15) / O.shift(-1) - 1).clip(-.95, 5)
b = pd.cut(RK.stack(), [0, 50, 100, 150]); h = have.stack().reindex(b.index); f = F14.stack().reindex(b.index)
t = pd.DataFrame({"b": b, "h": h, "f": f, "y": b.index.get_level_values(0).year}).dropna()
t["f"] -= t.groupby(t.index.get_level_values(0)).f.transform("mean")
print("share with a file"); print(t.pivot_table(index="b", columns="y", values="h", aggfunc="mean").round(2).to_string())
print("14-day return against the pool, has file"); print((100 * t[t.h].pivot_table(index="b", columns="y", values="f", aggfunc="mean")).round(1).to_string())
print("no file"); print((100 * t[~t.h].pivot_table(index="b", columns="y", values="f", aggfunc="mean")).round(1).to_string())
