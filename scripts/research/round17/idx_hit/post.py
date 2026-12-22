"""After the read: description of the frozen trades only (no new rule), and the design trade-off curve of both entries. post.py desc|curve"""
from rule import *
from book import groups
if sys.argv[1] == "desc":
    D = {n: pd.read_parquet(HIT / f"out/sealed_{n}.parquet") for n in ("A", "B")}
    m = load(True); f = feats(m); val = f["val20"].to_numpy(); tk = tick(m["R"].ffill().to_numpy()) / m["R"].ffill().to_numpy(float)
    for n, d in D.items():
        d["val"] = val[d.t, d.j] / 1e9; g = d.groupby(pd.cut(d.val, [0, 5, 20, 100, 1e6])).pct.agg(n="count", win=lambda p: 100 * (p > 0).mean(), be=be, net="mean").round(1); print(n, g.T.to_string())
        s = d.groupby("sym").pct.sum().sort_values(ascending=False); k = max(1, round(.05 * len(d))); r = np.random.default_rng(1); q = d.groupby("day").pct.agg(["sum", "count"]).to_numpy(float); i = r.integers(0, len(q), (10000, len(q)))
        mo = d.groupby(d.day.dt.to_period("M")).pct.agg(["sum", "count"]).to_numpy(float); im = r.integers(0, len(mo), (10000, len(mo)))
        print(n, "names", len(s), "ten best names, share of the sum", round(s.head(10).sum() / s.sum(), 2), "| net without the best 5% of trades", round(d.pct.sort_values().iloc[:-k].mean(), 2), "| p(mean<=0): days", (q[i, 0].sum(1) <= 0).mean(), "months", (mo[im, 0].sum(1) <= 0).mean(), "| entry days", len(q), "months", len(mo))
        x = d.sort_values("x").pct.to_numpy() > 0; print(n, "longest losing run", max(len(w) for w in "".join("w" if a else "l" for a in x).split("w")), "| without 2021 and 2025: win, be, net", [round(v, 1) for v in (lambda p: (100 * (p > 0).mean(), be(p), p.mean()))(d[~d.day.dt.year.isin((2021, 2025))].pct)])
    a, b = D["A"], D["B"]; print("B trades also held or bought by A within 5 sessions:", round(np.mean([((a.j == j) & (a.e <= e + 5) & (a.x >= e)).any() for j, e in zip(b.j, b.e)]), 2))
else:
    m, f, P = setup(); S = signals(m, f, P); G = groups(m); pr = f["smooth"].to_numpy(float); rows = []
    X = [("nothing sold early", 1 / 3, 1e9), *[(f"a third at {x} ATR", 1 / 3, x) for x in (1, 2.5, 4)], *[(f"half at {x} ATR", .5, x) for x in (1, 2.5)], *[(f"all at {x} ATR", 1., x) for x in (.5, 1, 1.5, 2.5, 4, 6)]]
    for n in ("A", "B"):
        F = fills_open(P, S[n], START, END)
        for nm, f1, tp in X:
            z, _ = line2(f"curve {n} {nm}", P, F, sl=6, f1=f1, tp1=tp, T=120, buystop=False); e, T = account(P, S[n], START, END, pr, group=G, f1=f1, tp1=tp); s = astats(e, T); rows.append(z | dict(cagr=s["cagr"], dd=s["dd"], sh=s["sh"]))
    show(rows, "name yr win be net net2x p5 aw al cagr sh dd".split()); pd.DataFrame(rows).to_csv("out/curve.csv", index=False)
