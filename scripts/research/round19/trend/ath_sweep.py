"""python ath_sweep.py <perp|spot|cb>: life-high breakouts, every sizing/exit version."""
import sys, time
from lab import *
kind = sys.argv[1]; M = Mkt(kind)
G = grid(N=(10, 30), k=(3., 4., 5., 6., 8.), units=(1, 3), kk=(0., 3., 8.), age=(15, 30, 60), agemax=(365, 99999), top=(50, 150, 9999), reg=("none", "btc100", "breadth"), flt=("ath", "ath+vol2"), risk=(.01, 1.))
for g in G: g.update(maxpos=100, cap=.05 if g["risk"] == 1. else .15)
t = time.time(); R, meta = {}, []
for i, g in enumerate(G):
    x, tr, gr = run(M, **g); s = stat(x); R[str(i)] = x.to_numpy(np.float32); r = np.sort(tr.R.to_numpy())[::-1]
    meta.append({**g, **s, "n": len(tr), "mR": r.mean(), "mRx": r[max(1, len(r) // 50):].mean(), "gross": gr.mean(), "years": years(x)})
    if i % 1000 == 0: print(i, len(G), round(time.time() - t), flush=True)
pd.DataFrame(R, index=M.idx).to_parquet(f"data/sw_ath_{kind}.parquet"); pd.DataFrame(meta).to_pickle(f"data/sw_ath_{kind}.pkl")
log(f"life-high {kind}", [(str(g), r, r["years"]) for g, r in zip(G, meta)]); print("done", round(time.time() - t))
