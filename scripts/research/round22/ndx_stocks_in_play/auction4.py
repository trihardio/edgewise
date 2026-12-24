"""The limit-on-open book paid at the real opening auction. Candidates and days of auction3.py; auction price = the largest print of the first 4 seconds; the yearly models score each name again with that price. -> data/auction4.parquet"""
import glob, numpy as np, pandas as pd
import model2 as M, model4 as G, book4 as B
from model import gram
D = M.D; z = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / "auction3/part_*.parquet"))]).reset_index(drop=True); w = z[z.s < 4].reset_index(drop=True); v = w.groupby(["d", "ls", "s", "price"], as_index=False)["size"].sum(); i = v.loc[v.groupby(["d", "ls"])["size"].idxmax()].set_index(["d", "ls"])
f = z.sort_values("s").groupby(["d", "ls"]).agg(first=("price", "first"), n=("s", "size"), tot=("size", "sum")); f["x"], f["xt"], f["xs"] = i.price, i.s, i["size"]; z["pv"] = z.price * z["size"]; f["vw"] = z.groupby(["d", "ls"]).pv.sum() / f.tot; f = f.reset_index()
p = pd.read_parquet(D / "picks_auction3.parquet").merge(f, on=["d", "ls"], how="left"); full = p.groupby("d").x.agg(lambda s: s.notna().mean()); p = p[p.d.isin(full[full > .6].index)]; b = B.a[B.a.d.isin(p.d.unique())]; mp = b.groupby("d").pu.mean().rename("mp"); print("days", p.d.nunique(), "names", len(p), "with a tick", round(p.x.notna().mean(), 3))
e = pd.concat([M.load(y)[M.F] for y in (2010, 2011, 2012)]); E1 = {f: np.unique(np.nanquantile(e[f], M.Q)) for f in M.F}; E2 = {f: np.unique(np.nanquantile(e[f], np.linspace(.005, .995, G.B - 3))) for f in M.F}; del e; E2 |= {"news": [.5, 1.5], "erl": [.5, 1.5, 2.5], "dow": [.5, 1.5, 2.5, 3.5], "dom": list(np.arange(1.5, 31))}
XX, YY, out, S = [], [], [], None
for y in range(2010, 2027):
    x = M.load(y); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3)
    if y >= 2022:
        s = x.merge(p.drop(columns="g"), on=["sym", "d"]).merge(mp.reset_index(), on="d"); r = s["first"] / s.o; sc = r.where((r - 1).abs() > .03, 1.0)  # a gap of 3%+ to the first trade is a scale fault of the tick source
        s["fr"], s["vr"] = (s.x / sc / s.o).fillna(1), (s.vw / sc / s.o).fillna(1); n = s.copy(); n["gap"] = (1 + s.gap) * s.fr - 1; n["xg"] = n.gap - n.sgap; n["ga"] = n.xg / n.atr; bb = np.linalg.solve(S[0] + np.eye(S[0].shape[0]) * 300, S[1])
        t = G.fit(np.concatenate(XX), np.concatenate(YY), np.concatenate([G.bins(s, E2), G.bins(n, E2)])); m = len(s)
        for k, q, g in (("e0", s, t[:m]), ("e1", n, t[m:])): s[k] = (g + bb[M.design(q, E1)[0]].sum(1) - s.mp) / 2 * s.atr * 1e4
        out.append(s[["sym", "d", "side", "adv", "atr", "gap", "o", "c", "sday", "fr", "vr", "x", "xt", "xs", "n_y" if "n_y" in s else "n", "e0", "e1"]].rename(columns={"n_y": "ticks"})); print(y, m, flush=True)
    idx, pp = M.design(x, E1); A, b_ = gram(idx, pp, u, np.ones(len(x))); S = [A, b_] if S is None else [S[0] + A, S[1] + b_]; XX.append(G.bins(x, E2)); YY.append((u - pd.Series(u).groupby(x.d.values).transform("mean").values).astype(np.float32))
o = pd.concat(out).reset_index(drop=True); o.to_parquet(D / "auction4.parquet")
o["r0"], o["r1"], o["r2"] = o.c / o.o - 1 - o.sday, o.c / o.o / o.fr - 1 - o.sday, o.c / o.o / o.vr - 1 - o.sday; g_ = lambda z: f"{z.mean() * 1e4:6.1f} t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f}"; days = pd.Index(sorted(o.d.unique()))
er = o.side * (o.fr - 1) * 1e4; print("bar's open better than the auction, bps a candidate:", round(er.mean(), 1), "t", round(er.groupby(o.d).mean().mean() / er.groupby(o.d).mean().std() * len(days) ** .5, 1), "| short", round(er[o.side < 0].mean(), 1), "long", round(er[o.side > 0].mean(), 1), "| auction second median", round(o.xt.median(), 2), "| more than 20 bps apart", round((er.abs() > 20).mean(), 2), "| by year", er.groupby(o.d.dt.year).mean().round(1).to_dict())
def book(q, r, g, cost=.0005):
    ok = o.side * o[q] > g; R = (o.side * o[r] - 2 * cost)[ok].groupby(o.d[ok]).sum().reindex(days).fillna(0); c = lambda sd: ok[o.side == sd].groupby(o.d).sum().reindex(days).fillna(0); return (R - .0002 * (c(1) - c(-1)).abs()) / 20, ok
print("net a day at 1x, 10 orders a side, 0.05% a side")
for g in (-1e9, 0, 10, 20, 30, 40):
    b0, k0 = book("e0", "r0", g); b1, k1 = book("e1", "r1", g); b2, k2 = book("e1", "r2", g); print(f"expected over {max(g, -1):3.0f}: backtest (bar's open) {g_(b0)} fills {k0.mean():.2f} | real auction {g_(b1)} fills {k1.mean():.2f} | difference {g_(b1 - b0)} | first 6 seconds' average price {g_(b2)} | a name gross: bar {(o.side * o.r0)[k0].mean() * 1e4:.1f}, auction {(o.side * o.r1)[k1].mean() * 1e4:.1f}")
