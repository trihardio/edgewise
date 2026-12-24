"""Was the $100m-a-day limit hindsight? Plain rule only (|signal| > bar), the yearly choice on the daily table of earlier years may now also pick no limit at all, larger names only, and either side. Then where in the day the gain comes, and placebos: the same names one session earlier, and leaders' signal of another report day."""
from echo import *
Rp = np.array(R); m0 = got & REP & (yr >= 2014); b = r.copy(); b["sp"] = np.sign(b.sg); b["a"] = b.sg.abs(); w = v.copy(); w["sp"] = np.sign(w.spm); w["a"] = w.spm.abs()
b = b[~((b.sp < 0) & (Rp[b.t - 1, b.q] <= -.10))]; w = w[~((w.sp < 0) & (Rp[w.t - 1, w.q] <= -.10))]; b["r_first"] = b.oc; G = {}
for lim in (5e7, 1e8, 2e8, 1e13):
    for lo in (7e8, 2e9):
        for th in (1.5, 2, 2.5, 3): f = lambda z: z[(z.dv < lim) & (z.mc >= lo) & (z.a > th)]; G[("%.0fm" % (lim / 1e6) if lim < 1e12 else "all", "%.1fbn" % (lo / 1e9), th)] = (f(b), f(w))
ks = list(G); XD = np.column_stack([run(G[k_][0], G[k_][0].sp, px="r_first", rt=10e-4) for k_ in ks]); XM = np.column_stack([run(G[k_][1], G[k_][1].sp, px="r_o30", rt=10e-4) for k_ in ks]); o = np.zeros(T); od = np.zeros(T); pk = {}
for y in range(2014, 2027): p_ = (yr >= 2011) & (yr < y); j = int((XD[p_].mean(0) / XD[p_].std(0)).argmax()); o[yr == y] = XM[yr == y, j]; od[yr == y] = XD[yr == y, j]; pk[y] = ks[j]
print("picked", pk); show("chain, 32 versions incl. all sizes", o, y0=2014); show("  its daily-table twin, same months", od, y0=2014); print("Sharpe of all 32 on minutes:", {" ".join(map(str, k_)): round(float(XM[m0, i].mean() / XM[m0, i].std() * 168 ** .5), 2) for i, k_ in enumerate(ks)})
g = G[("100m", "0.7bn", 2)][1]; print("gain before costs by the clock, bps:", {c: round(1e4 * float((g.sp * (g.r_o30 - g[c])).where(g.r_o30.abs() < .5).mean()), 1) for c in ("r_o31", "r_o32", "r_o35", "r_o45", "r_o60")}, "to the close", round(1e4 * float((g.sp * g.r_o30).where(g.r_o30.abs() < .5).mean()), 1))
OC_ = np.array(oc()); g2 = G[("100m", "0.7bn", 2)][0]
for d in (-5, -2, -1, 1, 2): t = np.clip(g2.t.values + d, 0, T - 1); a = tstat((g2.sp.values * OC_[t, g2.q.values]).clip(-.2, .2), g2.t.values); print("same names and sides, open to close %+d sessions away: %+.1f bps (t %.1f)" % (d, 1e4 * a[0], a[1]), end=" | ")
print("the day itself %+.1f (t %.1f)" % (lambda a: (1e4 * a[0], a[1]))(tstat((g2.sp * g2.oc).clip(-.2, .2), g2.t)))
