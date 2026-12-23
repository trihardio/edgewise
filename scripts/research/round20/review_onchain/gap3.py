"""Which part makes the gap: the scores, or everything after them? And which rule inside the score."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from drain import *
from drain import SC
LAB = H.parent / "onchain"; sys.path.insert(0, str(LAB)); import drainlib as L, cexlib as C              # noqa: E402
coins, q, u = load(); s, r, f, ok = market(coins); KM = {"all": "sum", "mean rank": "rank"}; ix = [c + "USDT" for c in coins]
def go(name, V, ok=ok): n = chain(V, r, f)[0][0]; print(f"{name:66s}", *(f"{a} {b}" for a, b in st(n).items()), flush=True)
def mine_from(S, ok=ok):
    V = {}
    for n in NS:
        o = {KM.get(e, e): pd.DataFrame(x, L.IDX, L.U).reindex(D).reindex(columns=ix).shift(-1).to_numpy("float64") for (e, m), x in S.items() if m == n and e != "mean rank"}; o["rank"] = rank_avg(o, ok)
        for k, x in o.items(): V[k, n] = target(x, ok)[0].astype("float32")
    return V
def lab_sig(X=L.X, blank=False, full=0.):
    S = {}
    for e, v in {**{e: [e] for e in X}, "all": list(X)}.items():
        fl, b = C.clean({k: X[k] for k in v}, L.U); big = b > 0
        for n in L.NS:
            m = b.where(big).rolling(n, min_periods=max(int(full * n), 1)).mean() if blank else L.nz(b.rolling(n).mean())
            S[e, n] = (-(fl.rolling(n).sum() / m)).where((b * L.pc > 5e5) & (big.rolling(n).mean() >= full)).shift(1).to_numpy()
    return S
go("mine", versions(q, u, ok)); go("lab scores, my eligibility, ranking, sleeves, prices and choice", mine_from(L.SIG))
lo = pd.DataFrame(L.live, L.IDX, L.U).reindex(D).reindex(columns=ix).shift(-1).fillna(False).to_numpy(bool); print("eligible a day, mine / lab", ok[-1000:].sum(1).mean().round(1), lo[-1000:].sum(1).mean().round(1), "agree", round(float((ok == lo)[600:].mean()), 4))
go("lab scores, lab eligibility, my rest", mine_from(L.SIG, lo), lo)
go("lab scores, days under the floor left out of the average", mine_from(lab_sig(blank=True))); go("same, and 80% of the days must have a balance", mine_from(lab_sig(blank=True, full=.8))); go("lab average, 80% of the days must have a balance", mine_from(lab_sig(full=.8))); go("lab average, every day must have a balance", mine_from(lab_sig(full=.999)))
def lab_chain(name, S):
    for n in L.NS:
        k = [pd.DataFrame(np.where(L.live, S[e, n], np.nan)).rank(axis=1, pct=True) for e in L.X]; S["mean rank", n] = (sum(x.fillna(.5) for x in k)).where(sum(x.notna() * 1 for x in k) >= 1).to_numpy()
    W = {(e, n, h): L.weights(x, h, True) for (e, n), x in S.items() for h in L.HS}
    for m in (1, 2): x = L.chain(W, 5, m, True)[0]; print(f"LAB CODE {name:50s} cost x{m}", L.st(x), L.yr(x), flush=True)
    return x
lab_chain("as published", lab_sig()); lab_chain("80% of the days must have a balance", lab_sig(full=.8)); lab_chain("every day must have a balance", lab_sig(full=.999)); lab_chain("days under the floor left out of the average", lab_sig(blank=True)); lab_chain("both", lab_sig(blank=True, full=.8))
