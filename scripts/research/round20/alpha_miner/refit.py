"""How often to choose again, and how far back to look. Same bag, picks renewed every 1, 3, 6 or 12 months, on all earlier weeks or only the last two years. refit.py tag lo"""
import sys; tag_, lo = sys.argv[1], int(sys.argv[2]); sys.argv = [sys.argv[0], tag_]
from s5 import *
F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(seed=99); g, c = G.copy(), C; g[:lo] = 0; g[lo + 3000:] = 0
def coefr(K, mon, look):
    cf = np.zeros((n, P.T), np.float32); d = list(pd.date_range("2022-01-01", "2026-12-01", freq=f"{mon}MS"))
    for i, s in enumerate(d):
        e = s2wk(s); a = 0 if look is None else max(s0, e - look * 73) - s0; k, w = divf(g[:, a:], c[:, a:], e - a, K, .2); t0 = P.idx.searchsorted(s) - 1; t1 = P.idx.searchsorted(d[i + 1]) - 1 if i + 1 < len(d) else P.T; cf[k, t0:t1] = w[:, None]
    return cf
s2wk = lambda s: P.idx.searchsorted(s) // 5     # only whole five-day blocks that ended before the date
for mon in (1, 3, 6, 12):
    for look in (None, 2): W2 = P.books(F, np.stack([coefr(K, mon, look) for K in (40, 100, 300)])); M = sum(W / np.abs(W).sum(1)[np.abs(W).sum(1) > 0].mean() / 3 for W in W2); log("refit", f"{tag} {lo} every {mon} months, {'all weeks' if look is None else '2 years'}", P.pnl(slow(M, 5))[0])
