"""1-22 December 2026, never read by round 20 or D-240's coin study: the plain book and the leaning hedge."""
from lib import *

P = perps()
U = P.uni(100)
M = np.vstack([U[:1] * 0., norm(U.astype(float))[:-1]])
i = int(P.idx.searchsorted(pd.Timestamp("2026-12-01", tz="UTC")))
for s in ("vol30", "vol90", "vol180"):
    S = P.sig(s)
    L, K = legs(P, S, U)
    rk = pd.DataFrame(np.where(U, S, np.nan)).rank(axis=1, pct=True).fillna(.5).to_numpy()
    T = np.vstack([U[:1] * 0., norm(U * 2 * rk)[:-1]])
    for nm, W in (("calm - wild", .5 * L - .5 * K), ("calm alone", L), ("wild alone", K), ("market alone", M), ("leaning hedge - flat hedge", .5 * M - .5 * T)):
        x = run(P, W, H=9999, K=1, start=i)
        print(s, nm, f"{((1 + x[x.index >= '2026-12-01']).prod() - 1) * 100:+.1f}%")
