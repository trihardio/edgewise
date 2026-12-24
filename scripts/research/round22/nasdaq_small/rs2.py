"""Short the year after a reverse split. Fee: round 20's model, which on 23 December 2026 was 2 to 2.5 times the real fee of just these names; shown at 0.45 x model (calibrated), at the full model and at double costs"""
from short22 import *
u = pd.read_parquet(W / "rs.parquet"); u = u[(u.k > 900) & (u.k < T - 1) & (u.p >= 2)].copy(); u["ent"] = u.k.astype(int); o = np.array([float(O[a, b]) for a, b in zip(u.ent, u.j)]); dv = np.array([float(DV[a, b]) for a, b in zip(u.ent, u.j)]); u["io"] = (SRC[u.j.values] == 1) & np.isfinite(o) & (o > .5) & (o < 2) & (dv > 0); u["hs"] = spread(u.j.values, u.ent.values, u.mc.values); u["fee"] = [float(FE[a - 1, b]) for a, b in zip(u.ent, u.j)]; u["sc"] = u.mc; ok = np.array([np.isfinite(P[a, b]) for a, b in zip(u.ent, u.j)]); u = u[ok]
print(len(u), "fee model median %.2f" % u.fee.median(), "half-spread median %.3f" % u.hs.median())
def go(nm, q, H, n, **k): x, g, t = short(q, H, n, **k); line(nm, x, g); print("     trades %d win %.2f mean %.3f fee %.3f" % (len(t), (t.ret > 0).mean(), t.ret.mean(), t.fee.mean()), flush=True); return x
for lo, hi in ((1e7, 4e7), (4e7, 2e9), (1e7, 2e9)):
    for f1 in (.6, 9):
        q = u[(u.mc >= lo) & (u.mc < hi) & (u.hs < .02) & (u.fee < f1)]
        for H in (63, 126, 250): go(f"${lo/1e6:.0f}-{hi/1e6:.0f}m fee model<{f1} H{H}", q, H, 40, feex=.45)
q = u[(u.mc >= 1e7) & (u.mc < 2e9) & (u.hs < .02) & (u.fee < .6)]; go("  full model fee, H126", q, 126, 40); go("  2x costs, H126", q, 126, 40, cost=2, feex=.9); go("  no hedge", q, 126, 40, feex=.45, hedge=0); go("  no stop", q, 126, 40, feex=.45, stop=99); w = q.copy(); w["ent"] += 5; w["io"] = False; go("  five sessions late", w[[bool(np.isfinite(P[min(a, T - 1), b])) for a, b in zip(w.ent, w.j)]], 126, 40, feex=.45)
