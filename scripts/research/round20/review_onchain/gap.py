"""Why my chain and the lab's differ: move my rebuild towards the lab one step at a time. Lab modules are only imported (no log call, no bytecode)."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from drain import *
from drain import SC, PC
LAB = H.parent / "onchain"; lab = pd.read_csv(LAB / "returns_exchange_drain.csv", index_col=0, parse_dates=True)["ret"].reindex(D).fillna(0).to_numpy()
print("lab csv", st(lab)); coins, q, u = load(); s, r, f, ok = market(coins); i = D.get_loc("2024-01-01"); par = D.year.to_numpy()
def go(name, V):
    (n, g, c, fu), W, p, R = chain(V, r, f); print(f"{name:44s}", *(f"{a} {b}" for a, b in st(n).items()), "| corr with lab", round(np.corrcoef(n[i:], lab[i:])[0, 1], 2), flush=True); return R, p
R0, p0 = go("mine", versions(q, u, ok))
mx = np.nanmax(np.where(np.isfinite(u), u, 0), 1); keep = (mx > 1e6)[:, None, :]                      # the lab's filter: coin ever held over $1M there, future included
go("+ only coins that EVER held $1M there", versions(np.where(keep, q, np.nan), np.where(keep, u, np.nan), ok))
past = np.maximum.accumulate(np.nan_to_num(u), 1) > 1e6; go("+ only coins that had held $1M by then", versions(np.where(past, q, np.nan), np.where(past, u, np.nan), ok))
fl = lambda a: np.stack([pd.DataFrame(x).ffill(limit=3).to_numpy() for x in a]); q3, u3 = fl(np.where(keep, q, np.nan)), fl(np.where(keep, u, np.nan))
def sc_lab(n):                                                                                          # missing days count as zero flow and zero balance, no minimum history
    big = u3 > 3e5; ch = np.zeros_like(q3); ch[:, 1:] = q3[:, 1:] - q3[:, :-1]
    with np.errstate(all="ignore"): g = np.abs(ch / np.concatenate([q3[:, :1], q3[:, :-1]], 1)); ch = np.where((g < .25) & big, ch, 0); ch = np.nan_to_num(ch); b = np.nan_to_num(np.where(big, q3, 0))
    pc_ = np.vstack([s[:1] * np.nan, s[:-1]]); o = {}
    for k, (a, z) in {**{e: (ch[j], b[j]) for j, e in enumerate(EX)}, "sum": (ch.sum(0), b.sum(0))}.items():
        m = roll(z, n, "mean", n); o[k] = np.where(z * pc_ > 5e5, -roll(a, n, "sum", n) / np.where(m > 0, m, np.nan), np.nan)
    return o
V = {}
for n in NS:
    o = sc_lab(n); o["rank"] = rank_avg(o, ok)
    for k, x in o.items(): V[k, n] = target(x, ok)[0].astype("float32")
R1, p1 = go("+ lab's treatment of missing days", V)
sys.path.insert(0, str(LAB)); import drainlib as L                                                     # noqa: E402
W = {(e, n, h): L.weights(x, h, True) for (e, n), x in L.SIG.items() for h in L.HS}; x5, pk, w, RL = L.chain(W, 5, 1, True); x5 = x5.reindex(D).fillna(0).to_numpy()
print("lab code rerun", st(x5), "| equal to its csv", bool(np.abs(x5 - lab).max() < 1e-6)); print("lab picks", pk); print("my picks", {k: ["/".join(map(str, z)) for z in v] for k, v in p0.items()})
KM = {"all": "sum", "mean rank": "rank"}; a = [((KM.get(e, e), n, h), (e, n, h)) for e, n, h in W]; keys = list(W)
o = [np.corrcoef(R0[m][i:], RL[keys.index(l)].reindex(D).fillna(0).to_numpy()[i:])[0, 1] for m, l in a]; print("version by version correlation: median", round(np.median(o), 2), "worst", round(min(o), 2))
sm = [st(R0[m])["sh"] for m, _ in a]; sl = [st(RL[keys.index(l)].reindex(D).fillna(0).to_numpy())["sh"] for _, l in a]; print("Sharpe 2024+ mean of versions: mine", round(np.mean(sm), 2), "lab", round(np.mean(sl), 2))
cross = np.zeros(T); cuts = [D.get_loc(c) for c in p0] + [T]
lw, sw = w; dW = lambda z: pd.DataFrame(z, L.IDX, L.U).reindex(D).fillna(0)
A = dW(lw - sw).shift(-1).fillna(0); A.columns = [c[:-4] for c in A.columns]; A = A.reindex(columns=coins).fillna(0).to_numpy(); print("lab weights on my prices", st(book(A, r, f)[0]), "weight outside my coins", round(float(np.abs(dW(lw - sw).to_numpy()).sum() - np.abs(A).sum()) / float(np.abs(A).sum()), 3))
