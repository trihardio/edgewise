"""Filing Drift: rolling choice of the vetoes, on top-ranked filings of earlier years only, then traded. Also the dilution list by year and at double costs, and against 300 random vetoes."""
import sys; sys.argv = ["us_vet.py", "drift", "0"]; import os, pathlib
ME = pathlib.Path(__file__).resolve().parent; src = open(ME / "us_vet.py").read(); head = src[:src.index('s0, c0, h0, d0 = st(')]; __file__ = str(ME / "us_vet.py"); exec(compile(head, "us_vet", "exec"))
XF = np.load("data/ev_p.npz")["x21"][r.u][q]; Y = yr[I]; HIT = {n: hit(ks, w) for n, (ks, w) in SETS.items()}
def line(l, k, c=1.): s, a, h, d = st(f(k, c)); s0, a0, h0, d0 = st(f(slice(None), c)); z = s - s0; print(f"{l:34s} {a0:.1f} -> {a:.1f} sharpe {h0:.2f} -> {h:.2f} dd {d0:.0f} -> {d:.0f} | by year", " ".join(f"{100 * v:+.1f}" for v in z.groupby(z.index.year).sum()), flush=True); return s, a, h
S = {}
for c in (1., 2.): S[f"dilution|{c:.0f}"] = line(f"dilution, cost {c:.0f}x", ~HIT["dilution"], c)
for w in (21, 42, 126): line(f"dilution, window {w}", ~hit(SETS["dilution"][0], w))
line("dilution without shelf", ~hit([k for k in SETS["dilution"][0] if k != "shelf"], 63)); line("dilution + late notices", ~(HIT["dilution"] | HIT["nt 126"]))
bad = np.zeros(len(J), bool); pk = {}
for y in range(2016, 2027):
    m = (Y < y) & np.isfinite(XF); u = []
    for n, v in HIT.items():
        a, z = XF[m & v], XF[m & ~v]
        if len(a) >= 15 and (a.mean() - z.mean()) / np.sqrt(a.var() / len(a) + z.var() / len(z)) < -1: u.append(n)
    pk[y] = u
    for n in u: bad |= HIT[n] & (Y == y)
print("rolling vetoes", pk, "trades vetoed", bad.sum(), "of", len(J)); s, a1, h1 = line("ROLLING", ~bad); line("ROLLING 2x", ~bad, 2.); 
for lab, v, a_, h_ in (("dilution", HIT["dilution"], *S["dilution|1"][1:]), ("ROLLING", bad, a1, h1)):
    Z = []
    for _ in range(300):
        o = np.zeros(len(J), bool)
        for y in range(2014, 2027): m = np.flatnonzero((Y == y) & ~v); n = int((v & (Y == y)).sum()); o[rng.choice(m, min(n, len(m)), replace=False)] = True
        Z.append(st(f(~o))[1:3])
    Z = np.array(Z); print(f"{lab}: random of the same number a year: cagr {np.median(Z[:, 0]):.1f} (95% {np.percentile(Z[:, 0], 95):.1f}), sharpe {np.median(Z[:, 1]):.2f} (95% {np.percentile(Z[:, 1], 95):.2f}); real beats {100 * (Z[:, 0] < a_).mean():.0f}% / {100 * (Z[:, 1] < h_).mean():.0f}%")
pd.DataFrame({"base": st(f(slice(None)))[0], "dilution": S["dilution|1"][0], "rolling": s}).to_parquet(ME / "data/drift_final.parquet")
