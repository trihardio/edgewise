"""python sweep.py <spot|perp> <L|S> : run the grid, save daily returns and log every version."""
import sys, time
from lab import *
kind, side = sys.argv[1:3]
M = Mkt(kind)
if side == "L":
    G = grid(N=(10, 20, 55, 100), k=(2., 3., 5., 8.), units=(1, 4), reg=("none", "btc100", "both", "breadth"), top=(10, 50, 150, 9999), score=("mom30", "vsurge"), flt=("", "squeeze", "vol2", "ath"), maxpos=(5, 20))
    for g in G: g.update(risk=.02 if g["maxpos"] == 5 else .01, cap=.3 if g["maxpos"] == 5 else .15)
else:
    G = grid(N=(5, 10, 20, 55), k=(1.5, 2., 3., 5.), units=(1, 3), sreg=("none", "btc100", "both", "alt50", "btc200", "breadth"), top=(10, 50, 150, 9999), score=("mom30", "liq"), maxpos=(8, 25), flat=(False, True))
    for g in G: g.update(risk=.01 if g["maxpos"] == 8 else .005, cap=.15 if g["maxpos"] == 8 else .06, side="S")
t = time.time(); R, meta = {}, []
for i, g in enumerate(G):
    x, tr, gr = run(M, **g)
    R[i] = x.to_numpy(np.float32)
    s = stat(x); w = tr[tr.R > 0]
    meta.append({**g, **s, "n": len(tr), "R": tr.R.mean(), "wr": len(w) / max(len(tr), 1), "gross": gr.mean(), "years": years(x)})
    if i % 1000 == 0: print(i, len(G), round(time.time() - t), flush=True)
D = pd.DataFrame(R, index=M.idx); D.columns = D.columns.astype(str)
D.to_parquet(f"data/sw_{kind}_{side}.parquet"); m = pd.DataFrame(meta); m.to_pickle(f"data/sw_{kind}_{side}.pkl")
log(f"sweep {kind} {side}", [(str(g), r, r["years"]) for g, r in zip(G, meta)])
print("done", len(G), round(time.time() - t))
