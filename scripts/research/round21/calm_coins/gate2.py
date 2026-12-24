"""Gated versions saved for the yearly choice (perps), and random coins under the same gate. `gate2.py <signal|random>`."""
from lib import *

P = perps()
U1 = P.uni(100)
b = pd.Series(P.c[:, P.btc], P.idx)
C = pd.DataFrame(P.c)
br = pd.Series(((C > C.rolling(50, min_periods=40).mean()).to_numpy() & U1).sum(1) / np.maximum(U1.sum(1), 1))
gates = {"always": np.ones(len(b), bool), "bull": (b > b.rolling(200, min_periods=100).mean()).to_numpy(), "bear": (b < b.rolling(200, min_periods=100).mean()).to_numpy(), "broad": (br > .6).to_numpy(), "narrow": (br < .4).to_numpy()}
G = {k: np.r_[0, v[:-1].astype(float)][:, None] for k, v in gates.items()}
out, w = {}, sys.argv[1]
if w == "random":
    ok = U1 & ~np.isnan(P.sig("vol180"))
    for j in range(16):
        S = pd.DataFrame(np.random.default_rng(100 + j).random((len(P.c) // 90 + 1, len(P.cols)))).loc[np.arange(len(P.c)) // 90].to_numpy()
        L, K = legs(P, S, ok)
        for st in (0, .5):
            out[f"{j}|{st}"] = run(P, .5 * G["bull"] * (L - K), stop=st)
else:
    S = P.sig(w)
    for top in (100, 200):
        U = P.uni(top)
        for q in (.2, .4):
            L, K = legs(P, S, U, q, ql=.2)
            for k, g in G.items():
                for st in (0, .5):
                    out[f"{w}|{top}|{q}|{st}|{k}"] = run(P, .5 * g * (L - K), stop=st)
d = pd.DataFrame(out)
d.to_parquet(HERE / f"data/gated_{w}.parquet")
for c in d:
    line(c, d[c], "gate2", show=False)
