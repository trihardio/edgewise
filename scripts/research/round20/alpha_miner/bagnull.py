"""The same bag search repeated on 8 shuffled copies of the returns: what luck alone finds, after costs. bagnull.py kind tag lo"""
import sys; kind, tag_, lo = sys.argv[1:4]; sys.argv = [sys.argv[0], tag_]; lo = int(lo)
from s5 import *
F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(R=N.shape[1], seed=99); cut = lambda g: np.concatenate([g[:lo] * 0, g[lo:lo + 3000], g[lo + 3000:] * 0])  # noqa: E731
for r in range(min(8, N.shape[1])):
    W3 = P.books(F, np.stack([coefw(P, cut(N[:, r]), C, w) for w in ("div40 .2", "div100 .2", "div300 .2")])); M = sum(W / np.abs(W).sum(1)[np.abs(W).sum(1) > 0].mean() / 3 for W in W3); x = P.null_pnl(slow(M, 5), r); s = log(f"null {kind}", f"shuffled {kind} {tag} {lo} copy {r}", x)
