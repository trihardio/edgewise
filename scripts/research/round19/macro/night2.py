"""Overnight premium sleeve at futures costs. Filters use the day session up to the close; `safe` versions use only the prior day."""
import numpy as np, pandas as pd, lib as L, night, warnings; warnings.filterwarnings("ignore")
n, d, C = pd.read_parquet(L.D / "night.parquet"), pd.read_parquet(L.D / "day.parquet"), night.C
A = ["SPY", "QQQ", "IWM", "GLD", "SLV"]
SIDE = pd.Series(dict(SPY=.5, QQQ=.5, IWM=.6, GLD=.5, SLV=1.5)) / 1e4
mult = pd.Series(np.where(n.index.year < 2010, 2.5, 1.0), n.index)
vol = n[A].ewm(span=60, min_periods=60).std().shift(1)          # known at yesterday's open
cost = pd.DataFrame(np.outer(mult * 2, SIDE), n.index, A)
tot = (1 + n[A]) * (1 + d[A]) - 1; rng = d[A]
ma = C[A].rolling(200).mean(); st = {}
yd = d[A].shift(1); yc = C[A].shift(1)                            # row t is the night ending at the open of t, so "today" is t-1
F = {"all": yd * 0 + 1, "after down day": (yd < 0) * 1.0, "after up day": (yd > 0) * 1.0, "above 200d": (yc > ma.shift(1)) * 1.0, "below 200d": (yc < ma.shift(1)) * 1.0,
     "down day above 200d": ((yd < 0) & (yc > ma.shift(1))) * 1.0, "all, 1.5x after down": yd * 0 + 1 + .5 * (yd < 0), "after down day, 2 days old": (d[A].shift(2) < 0) * 1.0,
     "no weekend": pd.DataFrame(np.outer(pd.Series(n.index, n.index).diff().dt.days == 1, np.ones(5)), n.index, A)}
G = {"index": A[:3], "metal": A[3:], "all5": A}
def sleeve(f, names, k=1.0, x=n, tgt=.10):
    w = f[names] * (1 / vol[names]); ok = x[names].notna() & w.notna(); w = w.where(ok, 0)
    cls = pd.Series({"SPY": 0, "QQQ": 0, "IWM": 0, "GLD": 1, "SLV": 1})[names]
    w = w.div(ok.T.groupby(cls).transform("sum").T.clip(lower=1)).div((ok.T.groupby(cls).sum() > 0).sum().clip(lower=1), axis=0)
    w = w * tgt / L.ANN
    y = (w * (x[names] - k * cost[names]).fillna(0)).sum(axis=1); return y, w
P = [("00-09", "2000", "2009"), ("10-17", "2010", "2017"), ("18-23", "2018", "2023"), ("24-26", "2024", "2026")]
if __name__ == "__main__":
    rows = []; keep = {}; dbl = {}
    for g, names in G.items():
        for k, f in F.items():
            y, w = sleeve(f, names); y = y["2000":]; y2 = sleeve(f, names, 2)[0]["2000":]; keep[f"{g}|{k}"] = y; dbl[f"{g}|{k}"] = y2; rows.append(L.trial("night", f"{g}|{k}", y, "2000"))
            print(f"{g:6s}{k:27s}", " ".join(f"{L.sr(y[a:b]):6.2f}" for _, a, b in P), f"all {L.sr(y):5.2f} 2x {L.sr(y2):5.2f} ret {100*y.mean()*252:5.1f}% vol {100*y.std()*L.ANN:4.1f} gross {w.sum(axis=1)['2000':].mean():.2f}")
    y, _ = sleeve(F["all"], A, x=tot); print("same assets held all day and night (1 trade cost each day):", " ".join(f"{L.sr(y[a:b]):5.2f}" for _, a, b in P), round(L.sr(y["2000":]), 2))
    y, _ = sleeve(F["all"], A, k=0, x=tot); print("  buy and hold, no cost:", " ".join(f"{L.sr(y[a:b]):5.2f}" for _, a, b in P), round(L.sr(y["2000":]), 2))
    L.log(rows); pd.DataFrame(keep).to_parquet(L.D / "Ynight.parquet"); pd.DataFrame(dbl).to_parquet(L.D / "Ynight_2x.parquet")
