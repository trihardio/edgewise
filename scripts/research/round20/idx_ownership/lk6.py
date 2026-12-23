"""Directors' own purchases again, now with a market switch on new entries, routine buyers left out, and groups of directors. Entry next open, hold 60 (or 120) sessions, 10 or 20 slots, Rp 1bn or 5bn stocks.
Rolling pick from earlier years; the same switch with random stocks bought on the same days as the luck check."""
import sys, itertools, numpy as np, pandas as pd, panel, lib; sys.path.insert(0, str(panel.R19)); import ix, lk3
x = lk3.table(); m = panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"]); c = m["close"].ffill(); D = c.index; i = D.searchsorted(x.t.dt.normalize()) - 1; x["cl"] = [c.iat[k, c.columns.get_loc(a)] if a in c.columns and k >= 0 else np.nan for k, a in zip(i, x.code)]
x["net"] = x.vb.fillna(0) - x.vs.fillna(0); d = x[x.ins & ~x.broker & ~x.repo & ~x.pay & (x.net > 0) & (x.px / x.cl).between(.93, 1.07)].sort_values("t").copy(); C = m["C"].ffill(limit=5); u = m["val20"] >= 1e9
g = d.groupby("code").t; d["gap"] = g.diff().dt.days.fillna(999); n30 = d.assign(o=1).set_index("t").groupby("code").o.rolling("30D").sum(); d["n30"] = n30.values if len(n30) == len(d) else np.nan; d = d.reset_index(drop=True)
o = d.assign(o=1).set_index("t").groupby("code").o.rolling("30D").sum().rename("n30b").reset_index().drop_duplicates(["code", "t"], keep="last"); d = d.drop(columns="n30").merge(o, on=["code", "t"], how="left")
k = (D.searchsorted(d.t.dt.normalize()) - 1).clip(0); up = C > C.rolling(100).mean(); d["up"] = [bool(up.iat[a, up.columns.get_loc(b)]) if b in up.columns else False for a, b in zip(k, d.code)]
E = {"all": d, "first in 60 days": d[d.gap > 60], "3+ filings in 30 days": d[d.n30b >= 3], "above its 100-day": d[d.up], "below its 100-day": d[~d.up]}
ew = (1 + m["mkt"]).cumprod(); b50 = ((C > C.rolling(50).mean()) & u).sum(axis=1) / u.sum(axis=1); G = {"none": np.ones(len(D), bool), "market > 50-day": (ew > ew.rolling(50).mean()).values, "breadth > 40%": (b50 > .4).values}
st = lambda r: (lambda s: (float(s["cagr"]), float(s["sh"]), float(s["dd"]), s["yr"]))(lib.stat(r)); R = {}; rows = []; T0 = {}
for e, gn, h, sl, mv in itertools.product(E, G, (60, 120), (10, 20), (1e9, 5e9)):
    r, T = ix.book(m, E[e][["code", "t"]], hold=h, slots=sl, minval=mv, gate=G[gn]); R[e, gn, h, sl, mv] = r; T0[e, gn, h, sl, mv] = T; a = st(r); rows.append((e, gn, h, sl, f"{mv/1e9:.0f}bn", *a[:3], len(T), *a[3].values())); lib.log("book", f"lk6 {e} | {gn} hold {h} slots {sl} val {mv:g}", "director purchases, switch on entries", f"cagr {a[0]} sharpe {a[1]} dd {a[2]}")
z = pd.DataFrame(rows, columns=["what", "switch", "hold", "slots", "val", "cagr", "sh", "dd", "n", "23", "24", "25", "26"]); print(z[z.hold.eq(60) & z.val.eq("5bn")].to_string(index=False)); print(z.groupby(["what", "switch"])[["cagr", "sh", "dd", "n", "23", "24", "25", "26"]].mean().round(1).to_string())
A = pd.DataFrame(R).fillna(0); o = []
for y in (2024, 2025, 2026): h = A.loc[:f"{y-1}-12-31"]; b = (h.mean() / h.std()).nlargest(5).index; o.append(A.loc[str(y), b].mean(axis=1)); print(y, [" ".join(map(str, q)) for q in b[:2]])
q = pd.concat(o); print("rolling 2024-26, best five", st(q)); lib.log("chain", "lk6 rolling", f"{A.shape[1]} books, best five", str(st(q))[:60]); q.rename("ret").rename_axis("date").to_csv(panel.H / "out/lk6_rolling.csv")
rng = np.random.default_rng(3); cd = np.array(C.columns); L = u.values; key = ("all", "breadth > 40%", 60, 10, 5e9); base = st(R[key]); liq = (m["val20"] >= 5e9).values; w = []
for _ in range(40): e = d[["code", "t"]].copy(); e["code"] = [rng.choice(cd[liq[a]]) for a in k]; w.append(st(ix.book(m, e, hold=60, slots=10, minval=5e9, gate=G["breadth > 40%"])[0])[:2])
w = np.array(w); print(key, base, "random stocks same days and switch: cagr mean %.1f p90 %.1f sharpe mean %.2f p90 %.2f as good %.2f" % (w[:, 0].mean(), np.quantile(w[:, 0], .9), w[:, 1].mean(), np.quantile(w[:, 1], .9), (w[:, 1] >= base[1]).mean()))
T = T0[key]; print("trades", len(T), "win", round((T.ret > 0).mean(), 2), "avg", round(T.ret.mean() * 100, 1), "median", round(T.ret.median() * 100, 1), "top 5 share", round(T.ret.nlargest(5).sum() / T.ret.sum(), 2), T.nlargest(5, "ret").code.tolist())
