from hedge import *
S = "13 hedge"; W0 = .5 * votes("L", 40) + .5 * votes("N", 30); np.save(ME / "data/W0.npy", W0)
def go(tag, W, frm="2011", cap=1e8, minw=.02, y=False, hk={}, **kw):
    r, t, i = run([], W=W, rate=RP, minw=minw, cap=cap, full=True, **kw); d = {}; q = hedged(r, i.inv, out=d, **hk)[frm:]; show(tag, q, y); print(f"{'':44s} h1 {half(q[:'2018']):.2f} h2 {half(q['2019':]):.2f} without 2026 { {k: float(v) for k, v in st(q[:'2025']).items()} } least margin {d['least_margin']:.2f}", flush=True); return q
r, t, i = run([], W=W0, rate=RP, minw=.02, full=True); show("no hedge", r["2011":]); print("   without 2026", st(r["2011":"2025"]))
for kap in (.25, .35):
    for x in (1 / (1 - kap), 1.5, 2.):
        for h in (0., .5, .75, 1.): go(f"dollars {kap:.0%}, votes x{x:.2f}, short {h} x stocks", g(W0, x), hk=dict(h=h, kap=kap))
print(); b = dict(h=.75, kap=.3); G = g(W0, 1.5); go("dollars 30%, x1.5, short .75", G, hk=b, y=True); go("  Rp 1bn", G, hk=b, cap=1e9); go("  2x IDX costs", G, hk=b, k=2.); go("  2x IDX, 3x hedge costs", G, hk={**b, "tc": .003, "borrow": .06, "move": .012}, k=2.); go("  6% a year equity premium against us", G, hk={**b, "drag": .06}); go("  hedge a day late", G, hk={**b, "lagh": 1}); go("  VanEck IDX fund", G, hk={**b, "tk": "IDX"}); go("  EEM instead", G, hk={**b, "tk": "EEM"}); go("  hedge only if breadth<.5", G, hk={**b, "h": np.where(BR < .5, .75, 0)}); go("  hedge only if breadth<.4", G, hk={**b, "h": np.where(BR < .4, .75, 0)}); go("  hedge only if EIDO-side IHSG under 200d", G, hk={**b, "h": np.where(m("X") < roll(m("X"), 200), .75, 0)})
