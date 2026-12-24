"""Neural Rank and Neural Three on one table: the reviewer's yearly choice among 144 shapes on five averaged net sets, traded order by order, then write-downs. r_neural.py old|new"""
import sys, pathlib; v = sys.argv[1]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; OUT = D0 / "out"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(D0 / f"mirror/{v}/scripts/research/round19/review_ml_idx"))
import numpy as np, pandas as pd, sim as S; from rolling import SH, kw, pick, scores
from sim import *
sc, g = scores("fin")[0], load("p")[1]
R = pd.DataFrame({f"{b}|{c}": sim(sc[b], g, start="2010-01-01", **kw(x)) for b in sc for c, x in SH.items()}); R.astype("float32").to_parquet(OUT / f"N_{v}_grid.parquet"); y = R.index.year; out = {}
gg = R[y >= 2011]; c = 100 * ((1 + gg).prod() ** (242 / len(gg)) - 1); print(v, "all 144 shapes, a year, 5/50/95%", c.quantile([.05, .5, .95]).round(1).tolist(), flush=True)
for how, lab in (("sharpe", "rank"), ("growth", "three")):
    pk = {Y: pick(R, y, Y, how) for Y in range(2011, 2027)}; plan = {Y: SH[pk[Y].split("|", 1)[1]] for Y in pk}; plan[2010] = plan[2011]; SS = np.vstack([sc[pk.get(Y, pk[2011]).split("|")[0]][days.year == Y] for Y in sorted(set(days.year))])
    print(v, lab, "picks", " ".join(f"{Y % 100}={w}" for Y, w in pk.items()))
    for l, k in (("none", {}), ("0.5", dict(dead=.5)), ("0.9", dict(dead=.9)), ("1.0", dict(dead=1.)), ("2x", dict(cost=2.))): S.DEAD.clear(); r = sim(SS, g, plan=plan, **k); out[f"{lab}|{l}"] = r; print(v, lab, l, stat(r[r.index.year >= 2011]), [(str(a), str(b.date()), round(float(w), 3)) for a, b, w in S.DEAD if k], flush=True)
for lab, k in (("ten40", dict(n=10, keep=40)), ("three12", dict(n=3, keep=12, use_gate=False))): r = sim(sc["sm"], g, **k); out[f"{lab}|none"] = r; print(v, "fixed", lab, stat(r))
pd.DataFrame(out).to_parquet(OUT / f"N_{v}.parquet")
