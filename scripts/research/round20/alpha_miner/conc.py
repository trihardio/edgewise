"""Fewer coins: the strongest N votes a side, equal risk, a coin leaves when it falls out of the best 3N. And the same formulas on the 50 most traded coins only. conc.py kind"""
from ens import *
import band as B
kind = sys.argv[1]; P = Panel(end="2026-12-01"); fs, M = load(kind, P); a0 = P.idx.searchsorted(pd.Timestamp("2022-01-01")) - 1; B.P, B.R, B.Nt = P, np.array(np.load(P.D / "ret.npy", mmap_mode="r")[:, :P.T]).T, P.net.T; V = P.vol.T
def conc(N, X=3, top=150, sm=1, wt="risk"):
    rk = np.load(P.D / "rank.npy", mmap_mode="r")[:, :P.T].T; S = slow(M * V, sm); out = np.zeros_like(M); L_, H_ = set(), set()
    for t in range(a0, P.T):
        z = np.where(P.u[:, t] & (rk[t] <= top), S[t], np.nan); ok = np.nonzero(np.isfinite(z))[0]; o = ok[np.argsort(-z[ok])]
        for side, st in ((o, L_), (o[::-1], H_)):
            st &= set(side[:N * X].tolist())
            for i in side:
                if len(st) >= N: break
                st.add(int(i))
        for st, sg in ((L_, .5), (H_, -.5)): i = np.array(sorted(st)); v = 1 / V[t, i] if wt == "risk" else np.ones(len(i)); out[t, i] += sg * v / v.sum()
    return out
for N in (5, 10, 20):
    for top in (150, 50):
        for wt in ("risk", "equal"): W = conc(N, top=top, wt=wt); x, tu = B.band(W, .004, "full", start=a0); log(f"conc {kind}", f"{kind} {N} a side of top {top} {wt} turn{tu:.2f}", x)
