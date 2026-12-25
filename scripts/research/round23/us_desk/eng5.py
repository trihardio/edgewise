"""Engine A with its weekly check spread over the five weekdays (a fifth each): weights by day, on the account's calendar -> data/eng5.npz"""
import sys, numpy as np, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parents[1] / "round22/us_books_2")); import eng_mix as M; E = M.E
def weights(x, size=3., volcap=.6, step=.2):
    e = x * size; e = e.mul((volcap / E.bookvol(e, M.r)).clip(upper=1).fillna(0), axis=0); e = e.div((e / E.LEV).sum(axis=1).clip(lower=1), axis=0); o = e.copy()
    for u in M.U:
        cur = 0.; v = e[u].to_numpy(); q = np.empty(len(v))
        for i, a in enumerate(v):
            if abs(a - cur) >= step or (a == 0 and cur != 0): cur = a
            q[i] = cur
        o[u] = q / E.LEV[u]
    return o.rename(columns=E.FUND)[M.cols].reindex(pd.to_datetime(M.d)).fillna(0).values
dp = M.eqr(E.dips(M.r, M.I_)); R_ = [M.eqr(M.rot(o)) for o in range(5)]; Ws = [weights((x + dp) / 2) for x in R_]; W1, Wm = Ws[0], np.mean(Ws, 0); W5 = weights((sum(R_) / 5 + dp) / 2)
days = np.load(H / "data/acct.npz")["days"]; g = np.searchsorted(M.d.astype("datetime64[D]"), days); assert (M.d.astype("datetime64[D]")[g] == days).all()
for n, w in (("first session", W1), ("five tranches", W5), ("mean of five", Wm)): r = M.runo(w)[0]; print(n, M.st(r, M.yr >= 2016), "same as saved" if n[0] == "f" and np.allclose(r, np.load(M.D / "eng_mix.npz")["b" if n[1] == "i" and n[2] == "r" else "T5"], atol=1e-6) else "")
np.savez(H / "data/eng5.npz", W1=W1[g], W5=W5[g], Wm=Wm[g])
