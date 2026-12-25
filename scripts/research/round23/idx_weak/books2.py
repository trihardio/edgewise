"""Nine live books with 15 versions of the earnings-yield flag, their majority vote, and 40 twins of the vote. books2.py <book> <twins> -> data/ey_<book>.parquet"""
import sys, pathlib, json, time; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; V = ME.parents[1] / "round21/vetoes"; sys.path.insert(0, str(V))
import idx_books as B, eyflag as E
from idx_flags import mask as omask
b, K = sys.argv[1], int(sys.argv[2]); days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); names = [str(c)[-4:] for c in names]; yr = days.year.values; L = pd.read_parquet(ME / "data/ey.parquet"); R = {"base": f(), "base2": f(cost=2.)}
P = {int(y): v for y, v in json.load(open(V / "data/roll_picks.json")).items()}; live = np.zeros((len(days), len(names)), bool)
for y, v in P.items():
    for x in v: k, n = (x.split(" ") + [None])[:2]; m = omask(days, names, [k], B.F, n=int(n) if n else None); live[yr == y] |= m[yr == y]
for q, n in E.VERS: R[f"{q}|{n}"] = f(E.mask(L, days, names, q, n), True)
v = E.vote(L, days, names); R |= {"vote": f(v, True), "vote no buy": f(v, False), "vote2": f(v, True, cost=2.), "vote late": f(E.vote(L, days, names, 3), True), "live": f(live, True), "live2": f(live, True, cost=2.), "live+vote": f(live | v, True), "live+vote2": f(live | v, True, cost=2.)}
rng = np.random.default_rng(99)
for k in range(K): R[f"twin{k}"] = f(E.vote(E.twins(L, rng), days, names), True)
pd.DataFrame(R).astype("float32").to_parquet(ME / f"data/ey_{b}.parquet"); print(b, "flagged share of the pool-days since 2021", v[days >= "2021-01-01"].mean().round(3), flush=True)
