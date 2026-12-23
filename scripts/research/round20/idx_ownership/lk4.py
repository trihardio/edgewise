"""A book that follows directors' own open-market purchases (filed within days, read at the next open): 24 versions, rolling pick from earlier years, random stocks bought on the same days."""
import sys, itertools, numpy as np, pandas as pd, panel, lib; sys.path.insert(0, str(panel.R19)); import ix, lk3
x = lk3.table(); m = panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"]); c = m["close"].ffill(); i = c.index.searchsorted(x.t.dt.normalize()) - 1; x["cl"] = [c.iat[k, c.columns.get_loc(a)] if a in c.columns and k >= 0 else np.nan for k, a in zip(i, x.code)]
x["net"] = x.vb.fillna(0) - x.vs.fillna(0); near = (x.px / x.cl).between(.93, 1.07); d = x[x.ins & ~x.broker & ~x.repo & ~x.pay & (x.net > 0) & near].sort_values("t"); print("director purchases", len(d), "stocks", d.code.nunique(), d.groupby(d.t.dt.year).size().to_dict()); st = lambda r: (lambda s: (float(s["cagr"]), float(s["sh"]), float(s["dd"]), s["yr"]))(lib.stat(r)); R = {}; rows = []
for lo, hold, slots, mv in itertools.product((0, 2e8), (20, 60, 120), (10, 20), (1e9, 5e9)):
    for co in (1, 2): r, T = ix.book(m, d[d.net > lo][["code", "t"]], hold=hold, slots=slots, minval=mv, cost=co); R[lo, hold, slots, mv, co] = r
    a, b = st(R[lo, hold, slots, mv, 1]), st(R[lo, hold, slots, mv, 2]); rows.append((f"{lo/1e6:.0f}m", hold, slots, f"{mv/1e9:.0f}bn", *a[:3], b[0], len(T), *a[3].values())); lib.log("book", f"lk4 directors >{lo:g} hold {hold} slots {slots} val {mv:g}", "event book", f"cagr {a[0]} sharpe {a[1]} dd {a[2]}")
print(pd.DataFrame(rows, columns=["min", "hold", "slots", "val", "cagr", "sh", "dd", "2x", "n", *[str(y)[2:] for y in a[3]]]).to_string(index=False)); A = pd.DataFrame(R).fillna(0); o = []
for y in range(2024, 2027): h = A.xs(1, axis=1, level=4).loc[:f"{y-1}-12-31"]; b = (h.mean() / h.std()).idxmax(); o.append(A[(*b, 1)].loc[str(y)]); print(y, b, end=" ")
z = pd.concat(o); print("\nrolling 2024-26", st(z)); mk = m["mkt"].reindex(z.index); print("equal-weight market", st(mk)); lib.log("chain", "lk4 rolling", "24 books", str(st(z))[:60]); z.rename("ret").rename_axis("date").to_csv(panel.H / "out/lk4_rolling.csv")
rng = np.random.default_rng(2); liq = m["val20"] >= 1e9; q = []; cd = np.array(m["C"].columns); D = m["C"].index
for _ in range(30):
    e = d[["code", "t"]].copy(); e["code"] = [rng.choice(cd[liq.values[max(0, D.searchsorted(t.normalize()) - 1)]]) for t in e.t]; q.append(st(ix.book(m, e, hold=60, slots=20)[0])[:2])
q = np.array(q); t = st(R[0, 60, 20, 1e9, 1]); print("directors", t[:2], "random stocks on the same days: cagr mean %.1f p90 %.1f, sharpe mean %.2f p90 %.2f, share as good %.2f" % (q[:, 0].mean(), np.quantile(q[:, 0], .9), q[:, 1].mean(), np.quantile(q[:, 1], .9), (q[:, 1] >= t[1]).mean()))
