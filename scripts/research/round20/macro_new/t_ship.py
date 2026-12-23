"""Dry-bulk and tanker shares (market effect removed) as a freight gauge: do they lead metals, grains, oil, currencies, equity indices? And trend in the freight ETF itself."""
import numpy as np, pandas as pd, base as B, net
y = pd.read_parquet(net.D / "yf.parquet"); C = y[[c for c in y if c.endswith("|Close")]]; C.columns = [c[:-6] for c in C]; r = C.pct_change(fill_method=None).clip(-.5, .5); spy = r.SPY
def grp(T, k=3):
    x = r[T]; g = x.mean(axis=1).where(x.notna().sum(axis=1) >= k); be = (g.rolling(250, min_periods=120).cov(spy) / spy.rolling(250, min_periods=120).var()).shift(1); return (g - be * spy).dropna()
S = dict(dry=grp(["SBLK", "GNK", "DSX", "PANL", "SB", "NMM"]), tank=grp(["FRO", "TNK", "DHT", "STNG", "INSW", "NAT"]), dry_raw=r[["SBLK", "GNK", "DSX", "PANL", "SB", "NMM"]].mean(axis=1)["2006":]); print({k: (str(v.index[0])[:10], round(v.std() * 1587, 1)) for k, v in S.items()})
MK = dict(metals=["COPPER", "SILVER", "PLAT"], oil=["CRUDE_W", "HEATOIL", "GASOILINE"], grain=["CORN", "SOYBEAN", "WHEAT"], fx=["AUD", "CAD", "NOK", "MXP", "BRE"], eq=["SP500", "KOSPI", "DAX", "NIKKEI", "FTSETAIWAN"], bond=["US10", "BUND"]); L = [x for v in MK.values() for x in v]; b = B.book(L, "2004"); days = b.z.index; rows = []
for k, s in S.items():
    cum = s.cumsum().reindex(days).ffill(limit=5)
    for n in (5, 21, 63, 126):
        d = cum.diff(n); z = (d / d.abs().rolling(500, min_periods=200).mean()).clip(-2, 2); f = pd.DataFrame({m: z * (-1 if m in MK["bond"] else 1) for m in L}).where(b.live); Y = B.single(b, f)["2007":]
        ys = {g: Y[v].mean(axis=1) for g, v in MK.items()}; a = pd.DataFrame(ys).mean(axis=1); B.log("shipping", f"{k} {n}d", a); rows.append((k, n, B.sr(a), B.sr(a[:"2016"]), B.sr(a["2017":]), *[B.sr(v) for v in ys.values()]))
print(pd.DataFrame(rows, columns=["gauge", "days", "all", "07-16", "17-26"] + list(MK)).round(2).to_string(index=False)); rows = []
p = C.BDRY.dropna(); op = y["BDRY|Open"].reindex(p.index); rb = p.pct_change(); v = rb.ewm(span=30).std() * np.sqrt(252); print("BDRY buy and hold %/yr", round(100 * ((p.iloc[-1] / p.iloc[0]) ** (252 / len(p)) - 1), 1), "vol", round(rb.std() * 1587), "volume $m a day by year", (p * y["BDRY|Volume"]).groupby(p.index.year if False else y.index.year).mean().div(1e6).round(2).to_dict())
for n in (5, 10, 20, 40, 60, 120):
    for ls in (0, 1):
        s = np.sign(p / p.shift(n) - 1); s = s.clip(lower=0) if not ls else s; w = (s * (.3 / v).clip(upper=1)).shift(2); pn = w * rb - w.diff().abs() * .003 - (w < 0) * w.abs() * .10 / 252; B.log("bdry_trend", f"{n}d {'ls' if ls else 'long'}", pn); rows.append((n, "long-short" if ls else "long only", B.sr(pn), B.sr(pn[:"2021"]), B.sr(pn["2022":]), pn.mean() * 25200))
print(pd.DataFrame(rows, columns="days side SR to21 22-26 %yr".split()).round(2).to_string(index=False))
