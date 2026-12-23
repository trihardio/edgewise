"""The lab's own code with small changes that its description does not rule out: is +10.1% typical of its neighbours? Imports only, nothing written there."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "onchain"))
import cexlib as C, drainlib as L                                                                        # noqa: E402
nz, U, live = L.nz, L.U, L.live
def sig(X=L.X, jump=.25, minusd=5e5):
    S = {}
    for e, v in {**{e: [e] for e in X}, "all": list(X)}.items():
        f, b = C.clean({k: X[k] for k in v}, U, jump); ok = b * L.pc > minusd
        for n in L.NS: S[e, n] = (-(f.rolling(n).sum() / nz(b.rolling(n).mean()))).where(ok).shift(1).to_numpy()
    for n in L.NS:
        r = [pd.DataFrame(np.where(live, S[e, n], np.nan)).rank(axis=1, pct=True) for e in X]; S["mean rank", n] = (sum(x.fillna(.5) for x in r)).where(sum(x.notna() * 1 for x in r) >= 1).to_numpy()
    return S
def run(name, S, K=5, m=1, s0="2023-03-01"):
    L.S0 = pd.Timestamp(s0); W = {(e, n, h): L.weights(x, h, True) for (e, n), x in S.items() for h in L.HS}; x = L.chain(W, K, m, True)[0]; t = L.st(x); out.append((t["cagr"], t["sh"])); print(f"{name:42s}", t, L.yr(x), flush=True); return x
out = []; S = sig(); run("as published", S)
for K in (3, 4, 6, 8, 10, 20, 45): run(f"best {K}", S, K)
for a in ("2023-01-15", "2023-02-01", "2023-04-01", "2023-06-01"): run(f"track record from {a}", S, s0=a)
for j in (.15, .2, .3, .4): run(f"jump cut {j}", sig(jump=j))
for d in (3e5, 1e6): run(f"least balance {d:.0f}", sig(minusd=d))
past = {e: tuple(x.where(v.cummax() > 1e6) for x in (q, v)) for e, (q, v) in L.X.items()}; S1 = sig(past); run("$1M filter as known on the day", S1); run("same, 2x cost", S1, m=2)
o = np.array(out[1:-1], float); print("neighbours", len(o), "median cagr, Sharpe", np.median(o, 0).round(2), "range", o.min(0), o.max(0), "| at or above the published return", int((o[:, 0] >= out[0][0]).sum()))
import etfgrid as G                                                                                      # noqa: E402
F = G.F.btc
for nm, hs in (("ETF chain as published", (4, 8, 12)), ("ETF chain without 04:00", (8, 12)), ("ETF chain 12:00 only", (12,))):
    W = G.grid(F, hs)
    for m in (1, 2): x = G.chain(W, 10, .0007 * m)[0]; print(nm, f"cost x{m}", G.st(x), G.yr(x), flush=True)
