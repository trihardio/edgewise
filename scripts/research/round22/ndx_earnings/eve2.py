"""Evening echo: how big, how biased, what a real fill leaves. Reads data/eve.parquet."""
from lab import *
r = pd.read_parquet(D / "eve.parquet"); r = r[~(r.yerr.abs() > .03)]; s = np.sign(r.sg); r["s"] = s; Rp = np.array(R); r = r[~((s < 0) & (Rp[r.t - 1, r.q] <= -.10))].copy(); r["ab"] = r.sg.abs(); r["dig"] = r.dv >= 1e8
r["tot"] = r.s * r.dA; r["night"] = r.s * (r.dA - r.dOC); h = lambda a, b: r[a] / r[b] - 1
def out_(px, qx, ex="cl", qe="qc"): return r.s * (r[ex] / r[px] - 1 - r.be * (r[qe] / r[qx] - 1))
r["y1c"] = out_("p1", "q1"); r["y1o"] = out_("p1", "q1", "o30", "qo"); r["oc"] = r.s * r.dOC; r["mv"] = r.s * (r.p1 / r.pc - 1 - r.be * (r.q1 / r.q0 - 1))
def f(c, m, cl=.25): a = tstat(r[c][m].clip(-cl, cl), r.t[m]); return "%+.0f(%.1f) n%d d%d" % (1e4 * a[0], a[1], a[2], a[3])
print("1. daily table, close before to close after and its night part, by whether evening bars were downloaded")
for lo, hi in ((1, 1.5), (1.5, 2.5), (2.5, 99)):
    for lab, m in (("have", r.have), ("not", ~r.have)): m = m & r.ab.between(lo, hi); print(f"  |s| {lo}-{hi} {lab:5s} whole {f('tot', m)} | night {f('night', m)} | day {f('oc', m)}")
print("2. first trade after 16:46 to the next open and close; move already made")
for dg in (False, True):
    for lo, hi in ((1, 1.5), (1.5, 2.5), (2.5, 99)): m = r.have & r.p1.notna() & r.ab.between(lo, hi) & (r.dig == dg); print(f"  {'$100m+' if dg else 'under $100m'} |s| {lo}-{hi} to open {f('y1o', m)} to close {f('y1c', m)} already {f('mv', m)} jump median {1e4 * r.jump[m].median():.0f} bps, mean {1e4 * r.jump[m].mean():.0f}, trades a night {r.nb[m].median():.0f}, minute of the first {r.k1[m].median() - 960:.0f}")
print("3. limit order at the first trade's price, filled only if a later minute (to 19:00) trades THROUGH it; and at the 16:00 close")
r["fill"] = np.where(r.s > 0, r.lo < r.p1 * (1 - 1e-6), r.hi > r.p1 * (1 + 1e-6)); r["fillc"] = np.where(r.s > 0, r.lo_all < r.pc * (1 - 1e-6), r.hi_all > r.pc * (1 + 1e-6)); r["yco"] = out_("pc", "q0", "o30", "qo"); r["ycc"] = out_("pc", "q0")
for dg in (False, True):
    for lo, hi in ((1.5, 2.5), (2.5, 99)):
        m = r.have & (r.nb >= 2) & r.ab.between(lo, hi) & (r.dig == dg); print(f"  {'$100m+' if dg else 'under $100m'} |s| {lo}-{hi}: at p1 filled {100 * r.fill[m].mean():.0f}% to open {f('y1o', m & r.fill)} to close {f('y1c', m & r.fill)}, unfilled to close {f('y1c', m & ~r.fill)} | at the close price filled {100 * r.fillc[m].mean():.0f}%, to close {f('ycc', m & r.fillc)}, unfilled {f('ycc', m & ~r.fillc)}")
print("4. second trade after the signal instead of the first; trades after 17:00"); r["qz"] = r.q1; r["y2"] = out_("p2", "q1"); r["y17"] = out_("p17", "q1")
for dg in (False, True): m = r.have & (r.ab > 1.5) & (r.dig == dg); print("  ", "$100m+" if dg else "under $100m", "2nd", f("y2", m & r.p2.notna()), "| 17:00+", f("y17", m & r.p17.notna()), "| same rows first", f("y1c", m & r.p2.notna()), "| will file later in the night", f("y1c", m & r.later & r.p1.notna()))
for a, b in ((2013, 2016), (2017, 2019), (2020, 2022), (2023, 2026)): m = r.have & (r.ab > 1.5) & r.p1.notna() & r.y.between(a, b); print("  ", a, b, "first trade to close", f("y1c", m), "$100m+", f("y1c", m & r.dig))
