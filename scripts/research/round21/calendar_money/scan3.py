import numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
from scan2 import line, C, O, r, I
print("\n\n@@@ scan3"); E3 = (("1990", "2005"), ("2006", "2015"), ("2016", "2026")); f, b = cal.pos(I); q = lambda mo: pd.Series(I.month.isin(mo), I)
print("# local indexes: quarter start 1-15 / other month starts / rest")
LI = "^BVSP ^MXX ^JKSE ^KS11 ^TWII ^STI ^HSI ^BSESN ^AXJO ^N225 ^GDAXI ^FTSE ^FCHI ^GSPTSE ^SSMI ^IBEX ^AEX ^GSPC".split(); r["LOC"] = r[LI[:8]].mean(axis=1); r["DEV"] = r[LI[8:]].mean(axis=1)
Q = cal.start(I, "Q", 1, 15); M = cal.start(I, "M", 1, 15) & q([2, 3, 5, 6, 8, 9, 11, 12])
for s in ["LOC", "DEV", "^GSPC"] + LI[:4]: line(f"q 1-15 {s}", r[s], Q, E3); line(f"other 1-15 {s}", r[s], M, E3)
print("\n# Ramadan (tabular Hijri dates, a day either way) and the 10 sessions after it"); 
def greg(y, m, d): jd = d + int(np.ceil(29.5 * (m - 1))) + (y - 1) * 354 + (3 + 11 * y) // 30 + 1948440 - 1; return pd.Timestamp("2000-01-01") + pd.Timedelta(days=jd - 2451545)
Ra = pd.Series(False, I); Pre = Ra.copy(); Po = Ra.copy()
for y in range(1410, 1449):
    a, z = greg(y, 9, 1), greg(y, 10, 1); Ra |= (I >= a) & (I < z); k = I.searchsorted(z); Po.iloc[k:k + 10] = True; k = I.searchsorted(a); Pre.iloc[max(0, k - 10):k] = True
print("check: Ramadan 1446 starts", greg(1446, 9, 1).date(), "(real 2025-03-01)")
r["MUS"] = r[["TUR", "EIDO", "EWM", "KSA", "QAT", "UAE"]].mean(axis=1) - r.EEM
for n, m in (("before", Pre), ("during", Ra), ("after", Po)):
    for s in ("MUS", "TUR", "EIDO", "EWM", "^JKSE", "KSA"): line(f"{n} {s}", r[s], m, E3)
print("\n# commodity index new-year rebalance: long last year's losers, short winners, by window (sessions of January)")
K = "CL=F NG=F GC=F SI=F HG=F ZC=F ZS=F ZW=F KC=F SB=F CT=F ZL=F PL=F".split(); W = pd.read_parquet(cal.D.parents[2] / "round20/idx_links/data/world.parquet"); W.index = pd.DatetimeIndex(W.index)
D = cal.D.parents[2] / "round20/idx_links/data/world"; P = {}
for k in K:
    p = D / (k.replace("=", "_") + ".parquet")
    if p.exists(): d = pd.read_parquet(p); P[k] = d.set_index(pd.to_datetime(d["date"]))["close"].astype(float) if "date" in d else d["close"]
    elif k in r: P[k] = C[k]
P = pd.DataFrame(P); P = P[P.index.weekday < 5]; R = P.pct_change(fill_method=None).clip(-.25, .25); fj, _ = cal.pos(R.index); print("have", list(P), str(P.index[0])[:10])
for u, v in ((1, 4), (5, 9), (1, 10), (10, 20)):
    o = []
    for y in range(2005, 2027):
        l = (1 + R.loc[str(y - 1)].fillna(0)).prod()[R.loc[str(y - 1)].count() > 200]; w = -(l.rank() - l.rank().mean()); w /= w.abs().sum(); x = R.loc[str(y)]; x = x[(x.index.month == 1)]; g = fj.reindex(x.index); o.append((y, (x[(g >= u) & (g <= v)][w.index].sum() * w).sum() * 100))
    o = pd.Series(dict(o)); print(f"jan {u}..{v}: mean {o.mean():.2f}% t {o.mean()/o.std()*len(o)**.5:.2f} up {(o>0).mean():.0%} since 2016 {o[2016:].mean():.2f}")
print("\n# hedging flow: last sessions of a month, dollar sold when US stocks led (foreign funds cut US and the hedge grows)")
sp = r.SPY; mtd = sp.groupby(I.to_period("M")).cumsum()
for k in (1, 2, 3, 4):
    for s in ("FXE", "FXB", "FXA", "FXY", "UUP"):
        g = mtd.shift(1).where(b == -k); g = g.groupby(I.to_period("M")).transform("max"); m = (b >= -k); line(f"last {k} {s} x sign SPY month", (r[s] * np.sign(g)).where(m, 0).where(r[s].notna()), m)
print("\n# year start: last year's worst country funds against the average; December and January")
CT = "EWZ EWJ EWG EWU EWC EWA EWW EWH EWT EWY EWS EWM THD EIDO EPHE INDA TUR EZA EPOL EWI EWP EWQ EWN EWL EWD EWK EWO EIS ARGT ECH EPU GREK MCHI VNM NORW ENZL".split()
for n, (u, v) in {"dec 1-15": (0, 0), "last 5 dec": (1, 1), "jan 1-5": (1, 5), "jan 1-15": (1, 15), "jan 6-20": (6, 20)}.items():
    o = {}
    for y in range(1998, 2027):
        l = r.loc[f"{y-1}-01":f"{y-1}-11", CT]; l = l.sum()[l.count() > 180]
        if len(l) < 8: continue
        g = l.nsmallest(max(3, len(l) // 6)).index; x = r.loc[f"{y-1}-12" if "dec" in n else f"{y}-01"]; j = np.arange(len(x)) + 1; x = x[j <= 15] if n == "dec 1-15" else x[-5:] if n == "last 5 dec" else x[(j >= u) & (j <= v)]
        o[y] = (x[g].sum().mean() - x[l.index].sum().mean()) * 100
    o = pd.Series(o); print(f"{n}: losers less average {o.mean():.2f}% t {o.mean()/o.std()*len(o)**.5:.2f} n {len(o)} since 2013 {o[2013:].mean():.2f}")
