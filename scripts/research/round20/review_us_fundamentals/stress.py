"""Stresses on the lab's scores with printed fills (R = corrected book), and on my own scores."""
from cmp import *; import duckdb
R = panel(); ok = W > 0; i0 = a + W; m16 = yr >= 2016
p = np.load("data/ev_p.npz"); spy, iwm = p["spy"], p["iwm"]
def reg(nm_, r):
    A = np.c_[np.ones(m16.sum()), spy[m16] - TB[m16], iwm[m16] - TB[m16]]; y_ = r[m16] - TB[m16]; w, *_ = np.linalg.lstsq(A, y_, rcond=None); e_ = y_ - A @ w; X_ = np.linalg.inv(A.T @ A); S_ = (A * e_[:, None]); V = X_ @ (S_.T @ S_) @ X_; print(f"   {nm_}: alpha {w[0] * 25200:.1f}% a year t {w[0] / V[0, 0] ** .5:.1f}, beta SPY {w[1]:.2f} IWM {w[2]:.2f}")
G, nm = grid(R, GR, i0, ok); r1, C = chain(G, nm); show("corrected chain", r1); reg("corrected chain", r1); s1 = nm.index(("50-300", .98, 21, 20)); reg("simple form", G[s1])
for Y in (2016, 2018, 2020, 2022, 2024, 2026): print("  ", Y, C[Y])
show("all 54 versions side by side, no choice", G.mean(0)); show("best ten", chain(G, nm, 10)[0]); show("best one", chain(G, nm, 1)[0]); g18 = [k for k, x in enumerate(nm) if x[0] == "50-300"]; show("the 18 versions of $50-300m, no choice", G[g18].mean(0)); q = [stats(G[k])["cagr"] for k in range(54)]; print("fixed versions a year: min/25/50/75/max", np.round(np.quantile(q, [0, .25, .5, .75, 1]), 1))
for c_ in (2., 3.): g, _ = grid(R, GR, i0, ok, cost=c_); show(f"{c_:.0f}x costs chain", chain(g, nm)[0]); show("   simple form", g[s1])
i1 = np.minimum(i0 + 1, T); g, _ = grid(R, GR, i1, ok); show("one session later", chain(g, nm)[0]); show("   simple form", g[s1])
for t_, x in (("$1m+ a day", dv >= 1e6), ("$250k+ a day", dv >= 2.5e5), ("Yahoo names only", SRC[j] == 1), ("without the 5 best picks (known after)", None)):
    if x is None:
        q = np.flatnonzero((GR > .97) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2) & ok & (i0 + 21 < T)); f_ = np.array([np.prod(1 + R[i0[k] + 1:i0[k] + 22, j[k]]) for k in q])
        for n_ in (5, 10, 25): x = np.ones(len(a), bool); x[q[np.argsort(-f_)[:n_]]] = False; g, _ = grid(R, GR, i0, ok & x); show(f"without the best {n_} picks: chain", chain(g, nm)[0]); show("   simple form", g[s1])
    else: g, _ = grid(R, GR, i0, ok & x); show(f"{t_}: chain", chain(g, nm)[0]); show("   simple form", g[s1])
u = GR > 0; rs = {k: v for k, v in zip([str(x) for x in np.load(L / "scores.npz").files], [None] * 20)}; SC = np.load(L / "scores.npz"); a_ = []
for k in SC.files: g, _ = grid(R, SC[k], i0 if k == "grand" else a + np.where(np.isfinite(SC[k]), 1, 1), ok if k == "grand" else np.isfinite(SC[k])); a_.append((k, round(stats(chain(g, nm)[0])["cagr"], 1)))
print("chain a year by score (lab fills except grand)", a_)
