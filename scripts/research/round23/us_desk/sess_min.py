"""Session Reports bought some minutes after acceptance instead of at the close: LSE minutes. Returns to that close and to the next opening and close."""
import glob; from rdlib import *
b = pd.concat([pd.read_parquet(f) for f in glob.glob(str(H / "data/min/olds_*.parquet"))]).drop_duplicates(["row", "time"]); f = pd.read_parquet(H / "data/fetch_sess.parquet").set_index("row"); t = pd.to_datetime(b.time).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None); b["t"] = t; o = []
for r, x in b.sort_values(["row", "t"]).groupby("row"):
    e = f.loc[r]; a = x[(x.t >= e.d0 + pd.Timedelta(minutes=570)) & (x.t < e.d0 + pd.Timedelta(minutes=960))]; n = x[(x.t >= e.day + pd.Timedelta(minutes=570)) & (x.t < e.day + pd.Timedelta(minutes=960))]
    if not len(a) or not len(n): continue
    q = dict(row=r, hs=e.hsc, z=e.z, c0=a.close.values[-1], o1=n.open.values[0], c1=n.close.values[-1], day=e.d0)
    for w in (2, 10, 20, 60): k = a[a.t >= max(e.et, e.d0 + pd.Timedelta(minutes=570)) + pd.Timedelta(minutes=w)]; q[f"p{w}"] = k.open.values[0] if len(k) else np.nan
    k = a[a.t < e.et]; q["b"] = k.close.values[-1] if len(k) else np.nan; o.append(q)
q = pd.DataFrame(o); p = lambda v: f"{100 * v.mean():+.2f}% (med {100 * v.median():+.2f}, n {v.notna().sum()}, t {v.mean() / v.std() * v.notna().sum() ** .5:.1f})"; print(len(q), "reports", q.day.min(), q.day.max(), "round trip of the spread %.2f%%" % (200 * q.hs.mean()))
print("last price before acceptance to 2 minutes after", p(q.p2 / q.b - 1)); [print(f"bought {w} min after: to that close", p(q.c0 / q[f"p{w}"] - 1), "| to the next close", p(q.c1 / q[f"p{w}"] - 1)) for w in (2, 10, 20, 60)]; print("bought at the close: to the next opening", p(q.o1 / q.c0 - 1), "| to the next close", p(q.c1 / q.c0 - 1))
