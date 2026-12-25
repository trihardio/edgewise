"""One row a fetched report: prices from the LSE minutes at every buying time, and returns to the closing price. -> data/mins_<tag>.parquet. usage: mins.py old|new"""
import sys, glob; from rdlib import *
tag = sys.argv[1]; b = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(H / f"data/min/{tag}_*.parquet")))]).drop_duplicates(["row", "time"]); f = pd.read_parquet(H / "data/fetch.parquet").set_index("row"); t = pd.to_datetime(b.time).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None); b["m"] = ((t - b.row.map(f.day)).dt.total_seconds() / 60).round().astype(int); out = []   # minutes from midnight of the buying day; the evening before is negative
P_ = pd.to_datetime(days)
for r, x in b.sort_values(["row", "m"]).groupby("row"):
    e = f.loc[r]; m, o, h, l, c, v = (x[k].values for k in ("m", "open", "high", "low", "close", "volume")); acc = (e.et - e.day).total_seconds() / 60; q = dict(row=r, acc=acc)
    day = (m >= 570) & (m < 960)
    if day.sum() < 20: continue
    q["open"], q["cl"], q["m0"] = o[day][0], c[day][-1], m[day][0]; q["mlast"] = m[day][-1]
    for a in (571, 575, 585, 600, 630): k = np.flatnonzero(day & (m >= a)); q[f"p{a}"] = o[k[0]] if len(k) else np.nan
    evening_end = np.floor(acc / 1440) * 1440 + 1200; pre = np.flatnonzero((m < acc) & (m >= acc - 700)); q["before"] = c[pre[-1]] if len(pre) else np.nan
    for w in (2, 5, 15, 30, 60):
        k = np.flatnonzero((m >= np.ceil(acc) + w) & (m < evening_end)); q[f"e{w}"], q[f"em{w}"] = (h[k[0]], o[k[0]]) if len(k) else (np.nan, np.nan); q[f"ew{w}"] = m[k[0]] - acc if len(k) else np.nan
        k = k[m[k] < m[k[0]] + 30] if len(k) else k; q[f"ev{w}"] = (v[k] * c[k]).sum() if len(k) else 0.
    for a, z_ in ((420, 480), (480, 540), (540, 565), (565, 570)): k = np.flatnonzero((m >= max(a, acc + 5)) & (m < z_)); q[f"pre{a}"] = c[k[-1]] if len(k) else np.nan; q[f"prev{a}"] = (v[k] * c[k]).sum() if len(k) else 0.
    out.append(q)
q = pd.DataFrame(out).set_index("row"); E = cand().set_index("row"); q = q.join(E[["j", "e0", "day", "sym", "z", "s", "g", "mc", "hsc", "r1", "x1", "eve", "late", "mn", "eo"]]); q.to_parquet(H / f"data/mins_{tag}.parquet"); print(tag, len(q), "of", b.row.nunique(), q.day.min().date(), q.day.max().date())
oc = q.cl / q.open - 1; print("opening to close: LSE against the daily table, median gap %.2f%%, over 1%%: %.1f%%" % (100 * (oc - q.r1).abs().median(), 100 * ((oc - q.r1).abs() > .01).mean())); good = (oc - q.r1).abs() < .02
u = good & (q.z > .95); p = lambda x: f"{100 * x.mean():+.2f}% (med {100 * x.median():+.2f}, n {x.notna().sum()}, t {x.mean() / x.std() * x.notna().sum() ** .5:.1f})"
print("to the close, z over .95: opening", p((q.cl / q.open - 1)[u])); [print(f"   from {a // 60:02d}:{a % 60:02d}", p((q.cl / q[f'p{a}'] - 1)[u])) for a in (571, 575, 585, 600, 630)]
g = u & q.eve & q.e15.notna(); print("evening reports with an evening price: opening", p((q.cl / q.open - 1)[g])); [print(f"   {w} min after, worst price of the minute", p((q.cl / q[f'e{w}'] - 1)[g]), "first price", p((q.cl / q[f'em{w}'] - 1)[g]), "traded in 30 min, median $%.0f" % q[f"ev{w}"][g].median()) for w in (2, 5, 15, 30, 60)]
print("reports of the evening without a price after 15 min", int((u & q.eve & q.e15.isna()).sum())); [print(f"   before the opening, last price up to {n}", p((q.cl / q[f'pre{a}'] - 1)[u])) for a, n in ((420, "08:00"), (480, "09:00"), (540, "09:25"), (565, "09:30"))]
gap = q.open / q.before - 1
for a, z_ in ((-1, -.02), (-.02, 0), (0, .02), (.02, .05), (.05, .1), (.1, 9)): print(f"   opens {100 * a:.0f} to {100 * z_:.0f}% from the price before the report:", p((q.cl / q.open - 1)[u & (gap > a) & (gap <= z_)]))
