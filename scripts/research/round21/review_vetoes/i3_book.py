"""One Jakarta book (reviewers' simulator through the lab's loader) with my flags. i3_book.py <book> [draws]"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "vetoes")); sys.dont_write_bytecode = True
import idx_books as B
from i_util import mask
b, N = sys.argv[1], int(sys.argv[2]); days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year; J = json.load(open(H / "data/my_idx_picks.json")); P = {int(y): [tuple(w) for w in v] for y, v in J["picks"].items()}
lab = {int(y): [(w.split()[0], int(w.split()[1]) if " " in w else (60 if w not in ("hasE", "msciout") else 0)) for w in v] for y, v in json.load(open(H.parent / "vetoes/data/roll_picks.json")).items()}
F = pd.read_parquet(H / "data/my_idx_flags.parquet"); FX = [("dirsell", 60), ("letE", 60), ("hasE", 0), ("join", 60), ("msciout", 0)]
def roll(F=F, P=P, lag=0, drop=()):
    o = np.zeros((len(days), len(names)), bool)
    for y, L in P.items(): L = [w for w in L if w[0] not in drop]; o[yr == y] = mask(F, days, names, L, lag)[yr == y]
    return o
R = {"base": f(), "base 2x": f(cost=2.), "fixed": f(mask(F, days, names, FX), True)}; M = roll(); R["rolling"] = f(M, True); R["rolling 2x"] = f(M, True, cost=2.); R["rolling, lab's picks"] = f(roll(P=lab), True); R["rolling 1 day late"] = f(roll(lag=1), True)
for k in ("dirsell", "join", "hasE"): R["rolling without " + k] = f(roll(drop=(k,)), True)
for k in (1, 3, 5): R[f"rolling without best {k}"] = f(roll(F[~F.code.isin(J["best"][:k])]), True)
R["only hasE+letE"] = f(mask(F, days, names, [("letE", 60), ("hasE", 0)]), True)
rng = np.random.default_rng(8)
for i in range(N):                                           # same stocks and lengths, other dates (3 to 18 months away)
    G = F.copy(); s = pd.to_timedelta(rng.integers(90, 540, len(G)) * rng.choice([-1, 1], len(G)), "D"); G["d0"] = G.d0 + s; G["d1"] = pd.to_datetime(G.d1) + s; R[f"moved|{i}"] = f(roll(G), True)
pd.DataFrame(R).to_parquet(H / f"data/i3_{b}.parquet"); print(b, "done", len(R), flush=True)
