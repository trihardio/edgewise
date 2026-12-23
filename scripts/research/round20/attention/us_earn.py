"""Results days. Event = 8-K item 2.02, by the second EDGAR took it. Reaction session e = the first session whose open comes after the filing (before 09:30 New York: that day; after: the next).
Signals use data to the close of e-2 (a planned date is public weeks ahead; here the true date is used for the study, the predicted date for the book).
A: buy the close of e-2... the open of e-1, sell the open of e+1 (holds the announcement). B: after it, buy the open of e+1, hold 5, 21, 63 sessions, split by attention on the day."""
from us_lib import *
from lib2 import log, yrs
r = oo(); u = universe(); R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); mkt = np.nanmean(np.where(u, r, np.nan), 1); x = np.nan_to_num(r) - np.nan_to_num(mkt)[:, None]; cx = np.vstack([np.zeros((1, N)), np.cumsum(x, 0)])
e = pd.read_parquet(ME / "data/ek.parquet"); e["cik"] = e.cik.astype(int); pos = cols.reset_index().groupby("cik")["index"].agg(list); t = pd.to_datetime(e.t).dt.tz_localize("UTC") if e.t.dt.tz is None else e.t; t = t.dt.tz_convert("America/New_York").dt.tz_localize(None)
late = (t.dt.hour * 60 + t.dt.minute) >= 9 * 60 + 30; d0 = t.dt.normalize(); i0 = days.searchsorted(d0); isd = np.isin(d0.values, days.values); e["i"] = i0 + (late.values & isd)
e["k"] = e.cik.map(pos); e = e.explode("k").dropna(subset=["k"]); e["k"] = e.k.astype(int); e = e[(e.i > 300) & (e.i < T - 3)].drop_duplicates(["k", "i"]).sort_values(["k", "i"]); gap = e.groupby("k").i.diff(); e = e[gap.isna() | (gap > 20)]; e = e[u[e.i.values - 2, e.k.values]]
print("events", len(e), "by hour known; per year", e.groupby(days.year[e.i.values]).size().to_dict())
i, k = e.i.values, e.k.values; car = lambda a, b: cx[np.minimum(i + b, T), k] - cx[np.minimum(i + a, T), k]                     # sum of market-adjusted open-to-open returns of sessions i+a .. i+b-1
e["yr"] = days.year[i]; e["ann"] = car(-1, 1); e["pre"] = car(-10, -1); e["d5"], e["d21"], e["d63"] = car(1, 6), car(1, 22), car(1, 64); e["reac"] = car(-1, 1)
for f in sorted(p.stem[2:] for p in O.glob("F_*.npy")):
    F = np.load(O / f"F_{f}.npy", mmap_mode="r"); e[f] = np.array(F[i - 2, k]); 
    if f in ("a1", "a3", "a7"): e[f + "_on"] = np.array(F[np.minimum(i, T - 1), k])
e["mom"] = np.array(roll(lr, 126)[i - 2, k]); e.to_parquet(ME / "data/events.parquet")
def table(col, y, sub=None, n=5):
    d = e if sub is None else e[sub]; d = d[d[col].notna() & d[y].notna()]; q = d.groupby("yr")[col].rank(pct=True); g = np.minimum((q * n).astype(int), n - 1); a = d.groupby(g)[y]; m = a.mean() * 1e4; hl = d[g == n - 1].groupby("yr")[y].mean() - d[g == 0].groupby("yr")[y].mean(); h, l = d[g == n - 1][y], d[g == 0][y]; tt = (h.mean() - l.mean()) / np.sqrt(h.var() / len(h) + l.var() / len(l))
    print(f"{col:9} {y:4} n{len(d):6} bp " + " ".join(f"{v:+5.0f}" for v in m) + f" | hi-lo {1e4 * (h.mean() - l.mean()):+5.0f} t{tt:+5.1f} yrs+ {int((hl > 0).sum())}/{len(hl)}", flush=True)
print("all events, bp: pre", round(e.pre.mean() * 1e4), "ann", round(e.ann.mean() * 1e4), "d5", round(e.d5.mean() * 1e4), "d21", round(e.d21.mean() * 1e4))
fs = [f for f in e.columns if f in "a3 a7 a28 yoy28 yoy91 acc logv att_mc prof umb_yoy4 umb_yoy13 umb_g4_13 umb_acc p_yoy28 p_yoy91 p_acc p_a28".split()]
for y in ("ann", "d21"):
    for f in fs: table(f, y)
print("-- after the reaction: attention on the day splits drift"); up, dn = e.reac > .03, e.reac < -.03
for nm, s in (("up", up), ("down", dn)):
    for f in ("a1_on", "a3_on", "logv"): 
        for y in ("d5", "d21", "d63"): print(nm, end=" "); table(f, y, s, 3)
