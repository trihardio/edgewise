"""Quick reads on the other missions: insider clusters by filing context, spin-offs, lock-up expiry, survivor-free momentum / 52-week high / weekly reversal, market timing from insider breadth."""
from sim import *
MC, Pf, DV20 = (np.load(D / f"{k}.npy", mmap_mode="r") for k in ("MC", "Pf", "DV20")); IW, SP = etf("IWM"), etf("SPY"); RT = terminal(R)
cat = duckdb.sql(f"select cik, form, min(fd)::date d0 from '{D}/cat.parquet' where form in ('10-12B','424B4','S-1','F-1','S-11','424B1') group by 1,2").df().pivot(index="cik", columns="form", values="d0")
# 1 insider clusters
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 25e3)]; f["pm"] = f.val30 / f.mc; x = cool(f[(f.nod >= 3) & (f.pm >= .001) & (f.mc < 5e9) & (f.fresh > 250)]).copy()
ev = duckdb.sql(f"select cik, form, fd::date d from '{D}/cat.parquet' where form in ('424B5','424B4','424B1','424B3','EFFECT','S-3','10-Q','10-K','8-K','SC 13D','SC 13D/A','S-1')").df(); ev["j"] = np.searchsorted(ciks, ev.cik); ev["k"] = np.searchsorted(days, ev.d.values.astype("datetime64[D]"), side="right")
def near(forms, back, fwd=0):
    g = {j: np.sort(v.k.values) for j, v in ev[ev.form.isin(forms)].groupby("j")}; return np.array([(lambda a: np.searchsorted(a, k + fwd, side="right") > np.searchsorted(a, k - back))(g.get(j, np.array([]))) for j, k in zip(x.j, x.k)])
def sh(nm, m): v = x[m]; print(f"  {nm:28s} n{len(v):5d}", *[f"a{h} {100 * v[f'a{h}'].mean():5.2f}/{100 * v[f'a{h}'].median():5.2f}" for h in (3, 5, 10, 20)], "win5", round((v.a5 > 0).mean(), 2))
A = np.ones(len(x), bool); off = near(["424B5", "424B4", "424B1", "424B3"], 15); er = near(["10-Q", "10-K"], 10); k8 = near(["8-K"], 5); d13 = near(["SC 13D", "SC 13D/A"], 21)
print("1 insider cluster"); sh("all", A); sh("offering prospectus <15d", off); sh("no offering", ~off); sh("10-Q/K <10d", er & ~off); sh("no 10-Q/K", ~er & ~off); sh("8-K <5d", k8 & ~off); sh("13D near", d13 & ~off); sh("CEO in it", x.ceo.values & ~off); sh("m21<-15%", (x.m21 < -.15).values & ~off); sh("m21>0", (x.m21 > 0).values & ~off); sh("pm>1%", (x.pm > .01).values & ~off); sh("lag 0-1d", (x.lagd <= 1).values & ~off); sh("sd<3%", (x.sd60 < .03).values & ~off); sh("gap>0", (x.gap > .03).values & ~off); sh("nod>=5", (x.nod >= 5).values & ~off)
# first price of each issuer
fp = np.array([np.flatnonzero(np.isfinite(P[:, j]))[0] for j in range(N)]); cI = np.r_[0, np.cumsum(np.log1p(IW))]
def drift(js, ks, hs, nm):
    o = [f"  {nm:28s} n{len(js):4d}"]
    for a, b in hs:
        r = [np.prod(1 + RT[k + a + 1:k + b + 1, j].astype("f8")) - np.exp(cI[k + b + 1] - cI[k + a + 1]) for j, k in zip(js, ks) if k + b < T and np.isfinite(Pf[k + a, j])]; r = np.clip(r, -1, 3); o.append(f"[{a},{b}] {100 * np.mean(r):5.1f}/{100 * np.median(r):5.1f} t{np.mean(r) / np.std(r) * len(r) ** .5:4.1f}")
    print(*o)
def first(col, lo, hi):
    c = cat[col].dropna(); j = np.searchsorted(ciks, c.index); k = np.searchsorted(days, c.values.astype("datetime64[D]")); m = (fp[j] - k >= lo) & (fp[j] - k <= hi) & (fp[j] > 5); j = j[m]; pj = np.array([np.nan_to_num(np.nanmax(MC[fp[i]:fp[i] + 80, i])) if np.isfinite(MC[fp[i]:fp[i] + 80, i]).any() else 0 for i in j]); return j[pj > 1e8], fp[j[pj > 1e8]]
print("2 spin-offs (10-12B, then a first price)"); j, k = first("10-12B", 5, 300); drift(j, k, ((1, 21), (21, 63), (21, 126), (21, 252), (126, 378)), "all"); y = yr[k]
for a, b in ((2010, 2014), (2015, 2019), (2020, 2026)): m = (y >= a) & (y <= b); drift(j[m], k[m], ((1, 21), (21, 126), (21, 252), (126, 378)), f"{a}-{b}")
print("3 IPOs (424B4)"); j, k = first("424B4", -3, 6); drift(j, k, ((1, 21), (21, 110), (110, 122), (122, 130), (130, 150), (21, 252)), "all"); y = yr[k]
for a, b in ((2010, 2016), (2017, 2026)): m = (y >= a) & (y <= b); drift(j[m], k[m], ((1, 21), (21, 110), (110, 122), (122, 130), (130, 150), (21, 252)), f"{a}-{b}")
# 4/5 cross-sections on names over $300m, price over $5
L = np.asfortranarray(np.cumsum(np.log1p(np.clip(np.array(RT), -.99, 3)), 0)); s0 = 400
def xs(sig, step, nm, mcmin=3e8):
    q = []; dts = []
    for t in range(s0, T - step - 1, step):
        ok = np.isfinite(P[t]) & (np.nan_to_num(MC[t]) > mcmin) & (np.nan_to_num(Pf[t]) > 5); v = sig(t); ok &= np.isfinite(v); rk = pd.Series(v[ok]).rank(pct=True).values; r = np.clip(np.exp(L[t + step][ok] - L[t][ok]) - 1, -1, 2); q.append([r[(rk > a) & (rk <= a + .1)].mean() for a in np.arange(0, .95, .1)] + [np.exp(cI[t + step + 1] - cI[t + 1]) - 1]); dts.append(yr[t])
    q = np.array(q); ann = 252 / step; d = q[:, :10] - q[:, 10:]; print(f"  {nm:22s} deciles over IWM, % a year", (d.mean(0) * ann * 100).round(1).tolist(), "top t", round(d[:, 9].mean() / d[:, 9].std() * len(d) ** .5, 1), "bottom t", round(d[:, 0].mean() / d[:, 0].std() * len(d) ** .5, 1))
print("4 momentum and highs, monthly"); xs(lambda t: L[t - 21] - L[t - 252], 21, "12-1 momentum"); xs(lambda t: L[t] - L[t - 251:t + 1].max(0), 21, "52-week high"); xs(lambda t: -np.array(RT[t - 60:t]).std(0), 21, "low volatility")
print("5 weekly reversal"); xs(lambda t: L[t] - L[t - 5], 5, "5-day return"); xs(lambda t: L[t] - L[t - 5], 5, "5-day return, >$2bn", 2e9)
# 6 market timing from the share of firms with insider buying
ag = pd.read_parquet(D / "agg.parquet"); b = ag[ag.code == "P"].set_index("d").offirms; s = ag[ag.code == "S"].set_index("d").offirms; ix = pd.DatetimeIndex(days)
b, s = (pd.Series(z.values, pd.DatetimeIndex(z.index)).groupby(level=0).sum().reindex(ix).fillna(0) for z in (b, s)); q = (b.rolling(21).sum() / (b.rolling(21).sum() + s.rolling(21).sum())); z = (q - q.rolling(504, min_periods=250).mean()) / q.rolling(504, min_periods=250).std(); sig = z.shift(1)
print("6 insider breadth z -> next 21 days"); 
for nm, m in (("IWM", IW), ("SPY", SP)):
    fw = pd.Series(np.log1p(m), ix).rolling(21).sum().shift(-21); print("  ", nm, [(f"{a}..{c}", round(100 * fw[(sig > a) & (sig <= c)].mean(), 2), int(((sig > a) & (sig <= c)).sum())) for a, c in ((-9, -1), (-1, 0), (0, 1), (1, 2), (2, 9))])
