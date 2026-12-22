"""What a real account can hold: smallest order 0.1 BTC / 1 ETH (coin-settled) or 0.01 BTC / 0.1 ETH (USDC-settled)."""
from run import *
import run
P0 = paths(); S = {(c, r.fri): r.S0 for c in O for r in O[c].itertuples()}
def lots(eq0, lot):
    # shortcut: lot count uses the starting account, not the grown one; upgrade if the account more than doubles
    Q = []
    for c, k, T, fri, d, pn, tot in P0:
        p = SIG[c][1].get(fri, np.nan)
        if not np.isfinite(p): continue
        L, H = np.clip(2 * (.75 - p), 0, 1), np.clip(2 * (p - .25), 0, 1); x = (L / NL if k in ISL else H / NS) * .5 * 7 / T
        if x <= 0: continue
        n = np.round(x * eq0 / (S[c, fri] * lot[c])) * lot[c] * S[c, fri] / eq0; Q.append((c, k, T, fri, d, pn * n / x, tot * n / x))
    r, t, _ = book(Q); return stat(r), len(t)
for nm, lot in (("coin-settled", {"BTC": .1, "ETH": 1.}), ("USDC-settled", {"BTC": .01, "ETH": .1})):
    for e in (5e3, 1e4, 25e3, 5e4, 1e5, 3e5, 1e6):
        s, n = lots(e, lot); print(nm, int(e), "cagr", float(s["cagr"]), "sh", float(s["sh"]), "dd", float(s["dd"]), "orders", n, [float(v) for v in s["yr"].values()])
h = {(c, r.k, r.T, r.fri): sum(l[5] for l in r.legs) for c in O for r in O[c].itertuples()}; Q = paths(basis="print"); 
for m in (.5, 1): 
    Q2 = [(*a[:5], np.r_[a[5][0] - m * h[a[:4]], a[5][1:]], a[6] - m * h[a[:4]]) for a in Q]; print("prints hi/lo minus", m, "x half-spread", {k: (float(v) if k != "yr" else [float(z) for z in v.values()]) for k, v in stat(book(Q2)[0]).items()})
for s in (.0, .5, 1, 2): print("spread x", s, {k: float(v) for k, v in stat(book(paths(spread=s))[0]).items() if k != "yr"})
