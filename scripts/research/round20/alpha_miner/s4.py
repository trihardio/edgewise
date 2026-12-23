"""Sameness of a stage-3 book, and what the picked formulas are."""
from s3 import *
from collections import Counter
F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(top=150); W = slow(scale(P.books(F, np.stack([coefs(P, G, C, 200, 0)]))[0], 0), 5); x, tu = P.pnl(W); x["2022":].rename("ret").rename_axis("date").to_csv(ME / "data/tmp_k200.csv")
np.save(ME / "data/W_k200.npy", W)
for y in (2022, 2024, 2026):
    k, w = pickf(G, C, yb[y], 200, 0); c = Counter(P.names[a] for i in k for op, a, b in F[i][0] if op == 0); print(y, "terminals", dict(c.most_common(14)), "modes", dict(Counter(F[i][1] for i in k)), "H", dict(Counter(F[i][3] for i in k)))
    a, b = yb[y], yb[y + 1]; r = (np.sign(w)[:, None] * G[k, a:b]); print("   next-year free sharpe of picks: median", np.median(sh(r)).round(2), "share > 0", (r.mean(1) > 0).mean().round(2))
    for i in k[:4]: print("   ", "+" if w[list(k).index(i)] > 0 else "-", P.txt(F[i])[:150])
x3 = P.pnl(W, 3)[0]; print("cost drag", stat(P.pnl(W, 0)[0]["2022":])["cagr"], stat(x["2022":])["cagr"], "late", stat(P.pnl(W, 1, 1)[0]["2022":])); print("net exposure", np.abs(W.sum(1))[-1700:].mean())
