"""Part 2: the same coin on Binance and Bybit around market-wide cascades, minute by minute."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"
E = pd.read_parquet(D / "events.parquet"); E["k"] = E.t.dt.strftime("%Y%m%d%H"); E = E.set_index("k")
X = []
for p in sorted((D / "m1").glob("*.parquet")):
    k, s = p.stem.split("_"); x = pd.read_parquet(p); x["m"] = (x.t - x.t.iloc[0]) // 60 - 30
    r = np.nanmedian(x.ac / x.bc)
    if abs(r - 1) > .2: x[["bo", "bh", "bl", "bc"]] *= 10 ** np.round(np.log10(r))
    b = np.nanmedian((x.ac / x.bc)[:20]) - 1                                # normal gap: median of the 20 minutes that end 10 minutes before the hour
    x["ev"], x["s"], x["side"], x["base"] = k, s, E.side[k], b
    x[[c for c in x if x[c].dtype == "float64"]] = x[[c for c in x if x[c].dtype == "float64"]].astype("float32"); X.append(x)
X = pd.concat(X, ignore_index=True); X.to_parquet(D / "m1all.parquet")
X["g"] = X.ac / X.bc - 1 - X.base; X["glo"] = X.al / X.bl - 1 - X.base; X["ghi"] = X.ah / X.bh - 1 - X.base
print("events", X.ev.nunique(), "coin-events", X.groupby(["ev", "s"]).ngroups, X.groupby("side").ev.nunique().to_dict())
q = lambda z: (z.abs() * 1e4).quantile([.5, .9, .99, .999]).round(1).tolist()
for sd in ("down", "up"):
    Z = X[X.side == sd]
    for a, b in ((-30, -10), (0, 60), (60, 120), (120, 209)):
        w = (Z.m >= a) & (Z.m < b); print(sd, "minutes", a, b, "|close gap| bps 50/90/99/99.9", q(Z.g[w]), "| lows", q(Z.glo[w]))
W = X[X.m >= -10].groupby(["ev", "s"]).agg(side=("side", "first"), mx=("g", lambda z: z.abs().max()), lomax=("glo", lambda z: z.abs().max()), signed=("glo", lambda z: z.iloc[z.abs().argmax()]))
W["y"] = W.index.get_level_values(0).str[:4]
print(W.groupby("side")[["mx", "lomax"]].quantile([.5, .75, .9, .95, .99]).mul(100).round(2).to_string())
print("mean worst gap by year, %\n", W[W.side == "down"].groupby("y")[["mx", "lomax"]].mean().mul(100).round(2).T.to_string())
print("share where Binance's low is the lower one", W[W.side == "down"].groupby("y").signed.apply(lambda z: round(float((z < 0).mean()), 2)).to_dict())
print(W.sort_values("lomax", ascending=False).head(10)[["lomax", "signed"]].mul(100).round(1).to_string())
for lv in (.005, .01, .02, .04):                                             # how long: from the first close gap over lv until under a quarter of it
    T, ev = [], set()
    for (e, _), z in X[X.m >= -10].groupby(["ev", "s"], sort=False):
        g = z.g.abs().to_numpy(); i = np.flatnonzero(g > lv)
        if len(i): j = np.flatnonzero(g[i[0]:] < lv / 4); T.append(j[0] if len(j) else 999); ev.add(e)
    print("gap over", lv, "coin-events", len(T), "events", len(ev), "minutes to a quarter 50/75/90%", np.percentile(T, [50, 75, 90]).tolist() if T else "")
