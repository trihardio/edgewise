"""Claim 1, blind: fresh-news rule on two scores that are not chosen by me: the round 21 reviewer's own model, and the live book's score with autumn 2026 in."""
from base import *; import sys
R = panel(); ev, sc, sel = np.load(RV / "ev.npz"), np.load(RV / "scores.npz"), np.load(RV / "sel.npz"); u = sc["u"]; at = np.load(RV / "attack.npz"); LA = {k[2:]: at[k] for k in at.files if k.startswith("L_")}
P, DV = (np.load(UF / f"{k}.npy", mmap_mode="r") for k in ("P", "DV"))
A = dict(i=ev["e0"][u], j=ev["j"][u], eo=ev["eo"][u], hc=sel["ch"] + .0005, sc=sel["GR"], mc=ev["mc"][u], ok=sel["base"])
j = LA["j"].astype(int); s = LA["a"].astype(int) + 1; i, eo = np.full(len(s), -1), np.full(len(s), np.nan)
for w in (3, 2, 1, 0): t = np.minimum(s + w, T - 1); ok = np.isfinite(P[t, j]) & ~((DV[t, j] == 0) & (SRC[j] == 1)) & (s + w < T); i = np.where(ok, t, i); eo = np.where(ok, np.where((w == 0) & LA["opn"], 1 / np.maximum(LA["g0"], 1e-9), np.nan), eo)
B = dict(i=i, j=j, eo=eo, hc=LA["hs"].astype("f8") + .0005, sc=at["G"], mc=LA["mc"], ok=(LA["px"] >= 2) & (LA["hs"] < .015) & (i >= 0) & np.isfinite(at["G"]))
LI = np.r_[0, np.cumsum(np.log1p(iwm))]; L = np.zeros((T + 1, N), "f4"); np.cumsum(np.log1p(np.maximum(R, -.999)), 0, out=L[1:])
out = {}
for nm, E in (("reviewer's score", A), ("live score", B)):
    E["age"] = age(E["j"], E["i"]); q = E["ok"] & (E["sc"] > .98) & (E["mc"] >= 5e7) & (E["mc"] < 2e9) & (E["i"] + 21 < T) & (yr[E["i"]] >= 2014); k = np.flatnonzero(q); a = E["age"][k]; e = E["i"][k]; op = np.isfinite(E["eo"][k]); f = np.exp(L[e + 22, E["j"][k]] - L[e + 1, E["j"][k]]) * np.where(op, 1 / np.where(op, E["eo"][k], 1), 1) - np.exp(LI[e + 22] - LI[e + 1]) * np.where(op, 1 / iwo[e], 1)
    print("\n==", nm, "picks over .98", len(k), "none found", (a < 0).mean().round(2)); print("  over IWM in 21 sessions by age:", " ".join(f"{lab}: {100 * f[w].mean():+.1f}% (n {w.sum()}, t {sh(f[w]) * w.sum() ** .5:.1f})" for lab, w in (("none", a < 0), ("0", a == 0), ("1", a == 1), ("2", a == 2), ("3-5", (a >= 3) & (a < 6)), ("6-10", (a >= 6) & (a < 11)), ("11+", a >= 11))))
    Ms, Is, TRs = {}, {}, {}
    for lim in (99, 2, 3, 4, 6, 11): Ms[lim], Is[lim], TRs[lim] = grid(R, E, E["age"] < lim)
    C0 = pick(Ms[99]); r0, v0 = chain(Ms[99], C0), chain(Is[99], C0); C3 = pick(Ms[3]); r3, v3 = chain(Ms[3], C3), chain(Is[3], C3); rL, vL, ch = limit_chain(Ms, Is); show("  as on paper", r0); show("  limit 3", r3); show("  limit chosen", rL); print("   ", ch); diff("limit 3 less paper", r3, r0); diff("chosen less paper", rL, r0)
    h0, f0, c0 = hedged(r0, v0); hL, fL, cL = hedged(rL, vL); h3, f3, _ = hedged(r3, v3); show("  hedged paper", h0); show("  hedged limit 3", h3); show("  hedged chosen", hL); print("   ", cL); diff("hedged 3 less paper", h3, h0); diff("hedged chosen less paper", hL, h0); show("  full hedge paper", f0); show("  full hedge chosen", fL); diff("full hedge", fL, f0)
    k, x = TRs[3][0], TRs[3][1]; m = yr[E["i"][k]] >= 2016; x = x[m]; print("  simple form trades", len(x), "days", len(np.unique(E["i"][k][m])), "win", (x > 0).mean().round(2), "mean", x.mean().round(3), "when wrong", x[x <= 0].mean().round(3)); show("  simple form, limit 3", Ms[3][SIMPLE]); show("  simple form, paper", Ms[99][SIMPLE])
    out |= {f"{nm[0]}_{a_}": b_ for a_, b_ in dict(r0=r0, rL=rL, r3=r3, h0=h0, hL=hL, h3=h3, v0=v0, vL=vL, v3=v3).items()}; out |= {f"{nm[0]}_E_{a_}": b_ for a_, b_ in E.items()}
np.savez(H_ / "data/fd1.npz", **out)
