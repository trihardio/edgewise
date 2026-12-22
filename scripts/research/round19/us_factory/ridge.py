"""Walk-forward ridge: each January fit on events whose trade had closed, score the next year's.
No feature may say whether a name is Yahoo-priced: that is the same as knowing it survived (it was in the first draft and flattered it). -> data/pred.parquet"""
from sim import *
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 5e4) & (f.mc < 5e9) & (f.nod >= 1)]; f["pm"] = f.val30 / f.mc
def X(f):
    l = lambda x: np.log(x.clip(lower=1e-9)); c = {"pm": l(f.pm), "mc": l(f.mc), "val": l(f.val30), "nod": f.nod.clip(1, 6), "nins": l(f.nins), "noff": f.noff.clip(0, 4), "fresh": (f.fresh > 250) * 1., "ceo": f.ceo * 1., "ten": f.ten * 1., "gap": f.gap.clip(-.1, .1), "gapa": f.gap.clip(-.1, .1).abs(), "m21": f.m21.clip(-.5, .5), "m126": f.m126.clip(-.7, 1), "m252": f.m252.clip(-.8, 1.5), "sd": l(f.sd60).fillna(-3.5), "hc": l(f.hc.clip(1e-4, 10)), "lag": f.lagd.clip(0, 5), "p": l(f.p), "nodpm": f.nod.clip(1, 6) * l(f.pm), "sm3": ((f.nod >= 3) & (f.mc < 1e9)) * 1., "fr3": ((f.nod >= 3) & (f.fresh > 250)) * 1.}
    return pd.DataFrame(c).fillna(0).values
F = X(f); c2 = 2 * cost_side(f)
for h in (5, 10, 20):
    y = np.asarray(f[f"a{h}"].clip(-.3, .5) - c2); pr = np.full(len(f), np.nan); q = np.full(len(f), np.nan)
    for Y in range(2013, 2027):
        s = np.flatnonzero(yr == Y)[0]; tr = np.asarray(f[f"x{h}"] < s) & np.asarray(f[f"x{h}"] > 0) & np.isfinite(y); te = np.asarray(f.y == Y); mu, sd = F[tr].mean(0), F[tr].std(0) + 1e-9; Z = (F[tr] - mu) / sd; ym = y[tr].mean()
        b = np.linalg.solve(Z.T @ Z + .02 * len(Z) * np.eye(Z.shape[1]), Z.T @ (y[tr] - ym)); pr[te] = (F[te] - mu) / sd @ b + ym; pt = np.sort(Z @ b + ym); q[te] = np.searchsorted(pt, pr[te]) / len(pt)
    f[f"pr{h}"], f[f"q{h}"] = pr, q; o = np.isfinite(q) & np.isfinite(y); print(h, "OOS IC", round(pd.Series(pr[o]).corr(pd.Series(y[o]), method="spearman"), 3), "net alpha by predicted bucket %", [round(100 * float(np.mean(y[o & (q >= a) & (q < b)])), 2) for a, b in ((0, .5), (.5, .8), (.8, .9), (.9, .95), (.95, 1.01))])
f.to_parquet(D / "pred.parquet"); names = "pm mc val nod nins noff fresh ceo ten gap gapa m21 m126 m252 sd hc lag p nodpm sm3 fr3".split(); print(sorted(zip(np.round(b * 100, 2), names))[:5], sorted(zip(np.round(b * 100, 2), names))[-6:])
a = np.flatnonzero(yr == 2013)[0]
for h in (5, 10, 20):
    for t in (.8, .9, .95):
        x = cool(f[f[f"q{h}"] >= t])
        for sl in (5, 10):
            s, tr, ex = sim(x, h, sl, rank=f"pr{h}", detail=True, a=a); print(f"h{h:2d} top{1 - t:.2f} slots{sl:2d} n{len(tr):5d} tr {100 * tr.ret.mean():5.2f}% win {100 * (tr.ret > 0).mean():.0f} expo {ex.mean():.2f}", stats(s), "2x cost", stats(sim(x, h, sl, rank=f"pr{h}", a=a, mult=2))["cagr"], "late", stats(sim(x, h, sl, rank=f"pr{h}", a=a, late=True))["cagr"], flush=True)
