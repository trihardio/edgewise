"""Rolling choice of band and edge each January, luck (random refusals of the same turnover) and stress for the two IDX changes."""
from ix import *
K3 = dict(rt=0 * rate, cmax=1 / 3 + 1e-9); W6 = np.load(ME / "data/W3_6.npy", mmap_mode="r"); G4 = [(b, e) for b in (.01, .015, .02, .025, .03, .035, .04, .05) for e in (0., .5, 1.)]; n = 0; keep = {}
def rep(nm, q, q2, o, o2, yrs=False):
    s, s2, G, G2 = stat(q), stat(q2), gap(q, o), gap(q2, o2); print(f"{nm:40s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} x{s['xsh']:.2f} DD {s['dd']:4.1f} ex1 {s['ex1']:4.1f} | {fg(G)} |2x {s2['cagr']:5.1f}% Sh {s2['sh']:.2f} DD {s2['dd']:4.1f} {fg(G2)}", flush=True)
    if yrs: print("      1x", " ".join(f"{100 * v:.0f}" for v in s["y"].values()), "| 2x", " ".join(f"{100 * v:.0f}" for v in s2["y"].values()))
rng = np.random.default_rng(7)
for bk, w, k, live in (("vote", {1: W("vote", 1), 2: W("vote", 2)}, {}, .01), ("three averaged", {1: np.array(W6[0], "float64"), 2: np.array(W6[1], "float64")}, K3, .02)):
    old = {cx: run(w[cx] if bk == "vote" else W("three", cx), live, cx=cx, **k) for cx in (1, 2)}; rep(f"== {bk}: live form", old[1], old[2], old[1], old[2], True); ch_ = {}; R = {}; p = {}; e1 = [i for i, g_ in enumerate(G4) if g_[1] == 1]
    for cx in (1, 2):
        R[cx] = np.stack([run(w[cx], b, cx=cx, edge=e, **k)["ret"] for b, e in G4]); n += len(G4); pk, ch_[cx] = rolling(R[cx]); r = R[cx][pk, np.arange(T)]; f = R[cx][G4.index((live, 0.))]; r[yr < 2013] = f[yr < 2013]; p[cx] = r
    rep("band and edge chosen each January", p[1], p[2], old[1], old[2], True); print("      chosen 1x", {Y: G4[c] for Y, c in ch_[1].items()}); keep[bk] = p[1]; np.save(ME / f"data/roll_{bk[:5]}.npy", np.stack([p[1], p[2]]))
    pe = {}
    for cx in (1, 2): pk, _ = rolling(R[cx][e1]); r = R[cx][e1][pk, np.arange(T)]; r[yr < 2013] = R[cx][G4.index((live, 1.))][yr < 2013]; pe[cx] = r
    rep("edge fixed, band chosen each January", pe[1], pe[2], old[1], old[2], True); np.save(ME / f"data/rolledge_{bk[:5]}.npy", np.stack([pe[1], pe[2]]))
    q = run(w[1], .03, edge=1, **k); tq = q["turn"][i0].mean(); lo, hi = 0., 1.          # random refusals of resizing orders at the same turnover
    for _ in range(12):
        pr = (lo + hi) / 2; b = np.where(rng.random((T, N)) < pr, .9, live).astype("float32"); tt = run(w[1], b, **k)["turn"][i0].mean(); lo, hi = (pr, hi) if tt > tq else (lo, pr)
    o0 = run(w[1], live, **k); d = []
    for _ in range(20): x = run(w[1], np.where(rng.random((T, N)) < pr, .9, live).astype("float32"), **k); d.append(gap(x, o0, 10)["dsh"])
    print(f"      luck: refusing {pr:.0%} of resizing orders at random (same turnover, 3% edge): dSh {np.mean(d):+.2f} ({min(d):+.2f} to {max(d):+.2f}); the rule {gap(q, o0, 10)['dsh']:+.2f}", flush=True); n += 20
    vw = np.array(g("vw"), "float32"); raw = np.array(g("raw_open"), "float32"); vw = np.where(np.isfinite(vw) & (vw > 0), vw, O).astype("float32"); raw = np.where(np.isfinite(raw), raw, O).astype("float32"); Cc = np.array(g("C"), "float32"); Cc = np.where(np.isfinite(Cc), Cc, O).astype("float32")
    for nm, kk in (("day average every year", dict(xb=vw, xs=vw)), ("Yahoo open every year", dict(xb=raw, xs=raw)), ("close of the day", dict(xb=Cc, xs=Cc)), ("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("half a tick", dict(tc=.5))):
        o, o2 = (run(w[cx] if bk == "vote" else W("three", cx), live, cx=cx, **(k | kk)) for cx in (1, 2)); q, q2 = (run(w[cx], .03, edge=1, cx=cx, **(k | kk)) for cx in (1, 2)); s = stat(o); rep(f"{nm} (live {s['cagr']:.1f}%, {s['sh']:.2f})", q, q2, o, o2); n += 2
trials("proof", n, "yearly choice, luck draws, stress")
