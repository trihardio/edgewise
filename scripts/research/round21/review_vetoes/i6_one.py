"""Which single stock's flags make the gain: lift one stock's flags at a time (lab flags, lab picks = the claimed list exactly). i6_one.py <book>, then all."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; sys.path.insert(0, str(V)); sys.dont_write_bytecode = True
from i_util import mask
S = lambda x: 100 * ((1 + x).prod() ** (242 / len(x)) - 1)
if sys.argv[1] == "all":
    R = {p.stem[3:]: pd.read_parquet(p)["2022":] for p in sorted((H / "data").glob("i6_*.parquet"))}; cs = sorted(set().union(*[set(z) for z in R.values()]) - {"full", "base"}); g = lambda z, c: z[c if c in z else "full"]
    P = pd.DataFrame({c: sum(g(z, c) for z in R.values()) / len(R) for c in ["base", "full"] + cs}).dropna(); y = lambda x, a: round(100 * ((1 + x[str(a)]).prod() - 1), 1)
    print("pooled", {c: (round(S(P[c]), 1), y(P[c], 2026)) for c in ("base", "full")}, "stocks", len(cs)); k = sorted(cs, key=lambda c: S(P[c]))
    print("lifting one stock's flags, pooled cagr and 2026, lowest first", [(c, round(S(P[c]), 1), y(P[c], 2026)) for c in k[:8]], "highest", [(c, round(S(P[c]), 1)) for c in k[-3:]])
    for b, z in R.items(): z = z.dropna(); b26 = {c: y(z[c], 2026) for c in z}; k = sorted(set(z) - {"base", "full"}, key=b26.get); print(b, "2026 base", b26["base"], "full", b26["full"], "lift", [(c, b26[c]) for c in k[:5]], "median lift", round(float(np.median([b26[c] for c in k])), 1))
    sys.exit()
import idx_books as B
b = sys.argv[1]; days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year; G = pd.read_parquet(V / "data/idx_flags.parquet")
lab = {int(y): [(w.split()[0], int(w.split()[1]) if " " in w else (60 if w not in ("hasE", "msciout") else 0)) for w in v] for y, v in json.load(open(V / "data/roll_picks.json")).items()}
M = np.zeros((len(days), len(names)), bool)
for y, L in lab.items(): M[yr == y] = mask(G, days, names, L)[yr == y]
T = pd.read_parquet(V / f"data/tr_{b}.parquet"); base, full = f(), f(M, True); pos = {str(c)[-4:]: i for i, c in enumerate(names)}; T = T[(T.sell >= "2022-01-01") & T.code.isin(pos)]
hit = sorted({q.code for q in T.itertuples() if M[max(days.searchsorted(q.buy) - 1, 0):days.searchsorted(q.sell), pos[q.code]].any()}); o = {"base": base, "full": full}
for c in hit: X = M.copy(); X[:, pos[c]] = False; o[c] = f(X, True)
pd.DataFrame(o).to_parquet(H / f"data/i6_{b}.parquet"); print(b, "stocks", len(hit), flush=True)
