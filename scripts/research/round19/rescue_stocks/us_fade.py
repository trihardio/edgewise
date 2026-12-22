"""Gap Drift turned round: short S&P 400/600 members after a big up day on heavy volume, hedged with MDY (beta 1). Each short w of equity, max gross 1. 5 or 10 bps a side + 1%/yr borrow; hedge 5 bps on its changes. Members known from 2011-04 (400) and 2021-04 (600)."""
from us_feat import *
Z = setup(); dt = Z["dt"]; O, H, L, C = (Z[k].astype(float) for k in "OHLC"); sy = list(Z["sym"]); s = sy.index("MDY"); lC = lag(C); r = C / lC - 1; gap = O / lC - 1; V = Z["DV"] / Z["raw"]; rv = V / roll(V, 20, "mean", 20); n = len(C); MS = (Z["sp400"] | Z["sp600"]) & (Z["raw"] > 5); BIG = Z["sp500"] | Z["ndx"]
sig = {"gapdrift": (gap > .04) & (rv > 3) & (C > O), "r12": (r > .12) & (rv > 3), "r15": (r > .15) & (rv > 3), "r8": (r > .08) & (rv > 3), "intra8": (C / O - 1 > .08) & (rv > 3)}
def sim(M, T, w=.05, cost=.001, side=-1, start="2011-05-01"):
    x = np.zeros(n); hedge_prev = 0.; pos = {}; a = dt.searchsorted(pd.Timestamp(start)); k = 0
    for t in range(a, n):
        p = 0.; new = [j for j in np.where(M[t - 1])[0] if j not in pos and np.isfinite(O[t, j]) and np.isfinite(C[t, j])]
        for j in list(pos):
            e = pos[j]; c = C[t, j]
            if not np.isfinite(c): p -= w * cost; del pos[j]; continue          # stops trading: closed at its last price
            p += side * w * (c / C[t - 1, j] - 1 if np.isfinite(C[t - 1, j]) else 0) - w * .01 / 252
            if t - e + 1 >= T: p -= w * cost; del pos[j]
        for j in new:
            if len(pos) * w >= 1: break
            p += side * w * (C[t, j] / O[t, j] - 1) - w * cost; pos[j] = t; k += 1; p -= side * w * (C[t, s] / O[t, s] - 1)
        h = (len(pos) - sum(e == t for e in pos.values())) * w; p -= side * h * (C[t, s] / C[t - 1, s] - 1) + .0005 * abs(len(pos) * w - hedge_prev); hedge_prev = len(pos) * w; x[t] = p
    return pd.Series(x, dt)[a:], k
def st(r): e = (1 + r).cumprod(); return f"{100 * (e.iloc[-1] ** (252 / len(r)) - 1):5.1f}% sh {r.mean() / (r.std() + 1e-12) * 252 ** .5:.2f} dd {100 * (1 - e / e.cummax()).max():.0f}"
yr = lambda r: " ".join(f"{str(y)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for y, g in r.groupby(r.index.year))
if __name__ == "__main__":
    for u, m in (("mid/small", MS), ("large", BIG)):
        for k, v in sig.items():
            for T in (5, 10, 20, 40): x, c = sim(v & m, T); print(f"{u} {k:9s} {T:2d} n{c} {st(x)} | {yr(x)}")
