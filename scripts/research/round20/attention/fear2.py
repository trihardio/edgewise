"""Fresh test of the attention clock, rule fixed before looking (fear1.py, 2018-2026): hold SPY when views of market and crisis articles stand below the middle of their own last two years, else bills.
Period 2008-2013 from the old page counts, never read before this test. Also QQQ."""
from lib2 import *
from fear1 import G
e = pd.read_parquet(RES / "round19/macro/data/etf.parquet"); adj = {s: e[f"Open|{s}"] * e[f"Adj Close|{s}"] / e[f"Close|{s}"] for s in ("SPY", "QQQ", "TLT")}; o = pd.DataFrame(adj)["2007-12-01":"2013-09-10"].dropna(how="all"); d = o.index; r = (o.shift(-1) / o - 1).fillna(0)
rt = pd.read_parquet(RES / "round19/macro/data/x_rates.parquet").DTB3; rt.index = pd.to_datetime(rt.index); cash = (rt.reindex(d, method="ffill").shift(1).fillna(0) / 100 / 252)
a = pd.read_parquet(ME / "data/wiki_macro_old.parquet"); cal = pd.date_range("2007-12-10", "2013-08-29"); V = a.pivot(index="d", columns="id", values="h").reindex(cal).fillna(0).astype(float); print("empty days", int((V.sum(axis=1) == 0).sum())); V = V.mask(V.sum(axis=1) == 0).ffill(); pos = np.searchsorted(cal, d)
rng = np.random.default_rng(0)
def shift_p(w, x, n=2000): w, x = w.to_numpy(), x.to_numpy(); m = (w * x).sum(); k = rng.integers(60, len(w) - 60, n); return np.mean([(np.roll(w, i) * x).sum() >= m for i in k])
for g in G:
    c = [k for k in G[g] if k in V and (V[k] > 0).mean() > .9]
    for seas in (0, 1):
        for f, s in ((3, 28), (7, 56), (14, 90)):
            z = np.log((V[c].rolling(f).mean() + 1) / (V[c].rolling(s).mean() + 1)); z = z - z.shift(364) if seas else z; y = z.mean(axis=1).shift(1); y = pd.Series(y.reindex(cal.append(pd.date_range(cal[-1] + pd.Timedelta(days=1), d[-1]))).to_numpy()[pos], d); q = y.rolling(504, min_periods=126).rank(pct=True); ok = q.notna()
            for t in ("SPY", "QQQ"):
                x = (r[t] - cash)[ok]; row = " ".join(f"{252e2 * x[(q[ok] >= lo) & (q[ok] < hi)].mean():+5.0f}" for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01))); w = (q[ok] < .5).astype(float); b = w * x - 2e-4 * w.diff().abs().fillna(0); log("fear_old", f"{t} {g} seas{seas} {f}/{s}", b, 252)
                print(f"{t} {g:7} n{len(c):2} seas{seas} {f}/{s:2} from {x.index[0].date()} buckets low..high {row} | below median sr{st(b, 252)['sr']:5.2f} hold sr{st(x, 252)['sr']:5.2f} p{shift_p(w, x):5.2f} | {yrs(b)}", flush=True)
