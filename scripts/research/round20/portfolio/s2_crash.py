"""Big Money Lean on 2025-10-10 if every coin sat at its worst price of the day at once: longs at the low, shorts at the high (same reading as round 19's crash.py)."""
from mix import *
D = R20 / "review_insider_crypto/data"; Z = np.load(D / "panel.npz", allow_pickle=True); W = np.load(D / "my_weights.npz")["W"]; C = [str(c) for c in Z["coins"]]; days = pd.DatetimeIndex(Z["days"])
P = R20.parent / "round17/data"; o, h, l = (pd.read_parquet(P / f"{k}.parquet") for k in ("open", "high", "low")); t = pd.Timestamp("2025-10-10", tz=o.index.tz)
print("coin names here / there:", C[:3], list(o.columns[:3]))
key = {c.split(":")[-1]: c for c in o.columns if c.startswith("binance")}
for lag in (1, 2):
    w = pd.Series(W[days.get_loc(pd.Timestamp("2025-10-10") - pd.Timedelta(days=lag))], C); w = w[w != 0]; k = [key.get(c.split(":")[-1]) for c in w.index]; ok = np.array([x is not None and np.isfinite(o.loc[t, x]) for x in k])
    kk = [x for x, y in zip(k, ok) if y]; v = w[ok].to_numpy(); up = (h.loc[t, kk] / o.loc[t, kk] - 1).to_numpy(float); dn = (l.loc[t, kk] / o.loc[t, kk] - 1).to_numpy(float)
    print(f"weights of {lag} day(s) before: gross {w.abs().sum():.2f}, priced {np.abs(v).sum():.2f}, worst-price loss {100*(np.where(v > 0, v*dn, 0).sum() - np.where(v < 0, -v*up, 0).sum()):.1f}% | longs' mean low {100*np.average(dn[v>0], weights=v[v>0]):.0f}%, shorts' mean high {100*np.average(up[v<0], weights=-v[v<0]):.0f}%")
g = np.abs(W).sum(1); print("gross mean %.2f max %.2f" % (g[g > 0].mean(), g.max()))
