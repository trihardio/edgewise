import sys
from lab import *
name, first = sys.argv[1], int(sys.argv[2]); t0 = sys.argv[3] if len(sys.argv) > 3 else None
D = pd.read_parquet(f"data/sw_{name}.parquet").astype(float); m = pd.read_pickle(f"data/sw_{name}.pkl")
print(name, D.shape, "all-config median by year", years(D.median(axis=1)*0) and " ".join(f"{str(y)[2:]}:{100*(((1+v).prod()-1).median()):+.0f}" for y, v in D.groupby(D.index.year)))
print("share of configs positive by year", " ".join(f"{str(y)[2:]}:{100*(((1+v).prod()-1)>0).mean():.0f}" for y, v in D.groupby(D.index.year)))
x = D.loc[D.index.year >= first].mean(axis=1); print("equal weight of ALL configs", {k: round(float(v), 2) for k, v in stat(x).items()}, years(x))
for how in ("mar", "sharpe", "cagr"):
    for k in (1, 20, 200):
        for w in (None, 3):
            x, p = rolling(D, first, k=k, how=how, window=w, t0=t0); s = stat(x)
            print(how, k, w, {a: round(float(b), 2) for a, b in s.items()}, years(x))
