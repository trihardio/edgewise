"""Crash Net rebuild, step 2: universe ranks per day and every 15m bar that trades through open*(1-m*v), with its exits.
Usage: c2_events.py THROUGH DELAY   (THROUGH = share below the limit that must trade; DELAY = bars between pricing and resting)"""
import sys, json, re, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; P2 = R.parent / "round16/p2_data"; OUT = Path(__file__).parent / "data"
THR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.001
DELAY = int(sys.argv[2]) if len(sys.argv) > 2 else 0
MEMES = len(sys.argv) > 3   # third argument: keep the memecoins in
MS = np.array([5, 7, 10, 14, 20.]); HS = np.array([1, 4, 12, 24]) * 4
d = pd.read_parquet(OUT / "days.parquet")
c = pd.read_csv(R / "statarb/data/coins.csv")
labmeme = set(c[c.cls == "meme"].symbol); known = set(c.symbol)
cg = {x["symbol"].upper() for x in json.load(open(R.parent / "round16/p2_crypto/data/coingecko/meme_p1.json"))}
base = lambda s: re.sub(r"^1(0{3,8}|M)", "", s.replace("USDT", ""))
meme = {s for s in d.sym.unique() if s in labmeme or (s not in known and base(s) in cg)}
d = d[(MEMES | ~d.sym.isin(meme)) & (d.med >= 2e6)].copy()
d["rk"] = d.groupby("day").med.rank(ascending=False, method="first").astype(int)
d["n"] = d.groupby("day").rk.transform("max")
d = d[d.rk <= 100].sort_values(["sym", "day"])
d.to_parquet(OUT / ("uni_memes.parquet" if MEMES else "uni.parquet"))
u = pd.read_csv(P2 / "universe.csv", parse_dates=["first_traded_bar", "last_traded_bar"]).query("use_series").set_index(["exchange", "symbol"])
ev = []; Q = pd.Timedelta(minutes=15)
for (ex, sym), g in d.groupby(["ex", "sym"]):
    r = u.loc[(ex, sym)]
    b = pd.read_parquet(P2 / ex / "15m" / f"{sym}.parquet", columns=["open", "high", "low", "close", "quote_volume"])
    b = b[(b.index >= r.first_traded_bar) & (b.index < r.last_traded_bar + pd.Timedelta(hours=1))]
    b = b[b.index >= g.day.min() - Q * 4]
    if b.empty: continue
    idx = pd.date_range(b.index[0], b.index[-1], freq="15min")
    b = b.reindex(idx)
    o, h, l, cl, qv = (b[k].to_numpy(float) for k in ["open", "high", "low", "close", "quote_volume"])
    nxt = b.open.bfill().to_numpy(float); nxt = np.append(nxt, cl[~np.isnan(cl)][-1]); n = len(o)
    ts = idx.asi8 // {"ns": 10**9, "us": 10**6, "ms": 1000, "s": 1}[idx.unit]
    day = pd.Series(np.arange(len(g)), index=g.day); di = day.reindex(idx.floor("D")).to_numpy()
    ff = P2 / ex / "funding" / f"{sym}.parquet"
    fc = np.zeros(n + 1)
    if ff.exists():
        f = pd.read_parquet(ff).rate; ft = f.index.round("min"); fs = ft.asi8 // {"ns": 10**9, "us": 10**6, "ms": 1000, "s": 1}[ft.unit]
        cum = np.concatenate([[0], np.cumsum(f.to_numpy(float))])
        fc = cum[np.searchsorted(fs, np.append(ts, ts[-1] + 900), side="right")]   # funding stamped at or before each bar open
    v = np.full(n, np.nan); ok = ~np.isnan(di); v[ok] = g.v.to_numpy()[di[ok].astype(int)]
    ref = np.concatenate([np.full(DELAY, np.nan), o[:n - DELAY]]) if DELAY else o
    for mi, m in enumerate(MS):
        L = ref * (1 - m * v)
        hit = np.flatnonzero((l <= L * (1 - THR)) & (L > 0) & ~np.isnan(o))
        for t in hit:
            lim = min(L[t], o[t]) ; T = lim + 0.8 * (ref[t] - lim); k = int(di[t])
            rec = [ex, sym, ts[t], mi, g.rk.iat[k], g.n.iat[k], ref[t], lim, l[t], cl[t], qv[t], v[t], nxt[min(t + 1, n)], fc[min(t + 1, n)] - fc[t]]
            hh = h[t + 1:t + HS[-1]]; w = np.flatnonzero(hh >= T * 1.001); ft = t + 1 + w[0] if len(w) else 10**9
            mid = (ts[t] // 86400 + 1) * 86400; pm = t + (mid - ts[t]) // 900
            pmid = nxt[pm] if pm < n else np.nan
            for H in HS:
                x = min(t + H, n); rec += [x - t, nxt[x], fc[x] - fc[t]]
                if ft < t + H: rec += [ft - t, T, fc[ft] - fc[t], 1]
                else: rec += [x - t, nxt[x], fc[x] - fc[t], 0]
            ev.append(rec + [pmid, T])
cols = ["ex", "sym", "ts", "mi", "rk", "n", "ref", "lim", "low", "close", "qv", "v", "o1", "f1"]
for H in [1, 4, 12, 24]: cols += [f"nx{H}", f"np{H}", f"nf{H}", f"tx{H}", f"tp{H}", f"tf{H}", f"tr{H}"]
e = pd.DataFrame(ev, columns=cols + ["pmid", "T"]).sort_values(["ts", "sym", "mi"])
name = f"ev_{THR}_{DELAY}{'_memes' if MEMES else ''}.parquet"; e.to_parquet(OUT / name)
if MEMES: pd.Series(sorted(meme)).to_csv(OUT / "memes.csv", index=False)
print(name, len(e), e.groupby(pd.to_datetime(e.ts, unit="s").dt.year).size().to_dict(), "coins", d.sym.nunique(), "med n", d.groupby(d.day.dt.year).n.median().to_dict())
