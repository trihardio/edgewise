"""Filings of the whole market as a thermometer: 63-session count of an event type over the count a year earlier (no season), known the evening before. Does it say when to hold small caps (IWM), large caps (SPY) or cash?
Rolling: each January pick the type and direction with the best earlier Sharpe ratio (5+ years), long the index when the reading is on the good side of its own trailing 3-year median, else cash."""
from base import *
e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "k"]).set_index("o"); t = pd.read_parquet(W / "lib_t.parquet"); t["k"] = e.k.reindex(t.o.values).values; TY = [x for x, n in t.groupby("ty").size().items() if n >= 1500 and not ("+" in x and "3.02+1.01" not in x)]
S = {}
for x in TY:
    c = np.bincount(t.k.values[(t.ty == x).values], minlength=T).astype(float); s = pd.Series(c).rolling(63).sum(); S[x] = np.log((s + 3) / (s.shift(252) + 3)).shift(0).values   # count includes filings acted on at session k's open
S = pd.DataFrame(S); med = S.rolling(756, min_periods=300).median(); up = (S > med).where(med.notna() & S.notna())
A = int(np.searchsorted(days, np.datetime64("2012-06-01")))
for ix in ("IWM", "SPY"):
    r = B[ix]; res = []; Rr = {}
    for x in TY:
        for d in (1, -1):
            p = (up[x] if d > 0 else 1 - up[x]).fillna(0).values; ps = np.r_[0, p[:-1]]; q = r * ps - np.abs(np.diff(np.r_[0, ps])) * .0005; Rr[(x, d)] = q   # traded at the close of the day it is known
            res.append((x, d, q[A:].mean() / q[A:].std() * 252 ** .5, ps[A:].mean()))
    m = pd.DataFrame(res, columns=["ty", "d", "sh", "exp"]).sort_values("sh", ascending=False); bh = r[A:].mean() / r[A:].std() * 252 ** .5; print(ix, "buy and hold sharpe %.2f" % bh, "best:", "; ".join(f"{a.ty}{'+' if a.d > 0 else '-'} {a.sh:.2f}/{a.exp:.2f}" for a in m.head(8).itertuples()))
    Q = pd.DataFrame(Rr); ch = np.zeros(T); names = []
    for Y in range(2017, 2027):
        c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); z = Q.iloc[A:c]; b = (z.mean() / z.std()).idxmax(); m = yr == Y; ch[m] = Q[b].values[m]; names.append(f"{Y % 100}:{b[0]}{b[1]:+d}")
    m = yr >= 2017; f = lambda v: "cagr %.1f sh %.2f dd %.0f" % (100 * (np.prod(1 + v) ** (252 / len(v)) - 1), v.mean() / v.std() * 252 ** .5, 100 * (1 - np.cumprod(1 + v) / np.maximum.accumulate(np.cumprod(1 + v))).max()); print(ix, "rolling", f(ch[m]), "| hold", f(r[m]), "|", "; ".join(names)); print("types", len(TY))
