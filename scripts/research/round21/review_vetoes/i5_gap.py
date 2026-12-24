"""Why my 2026 is lower than the lab's: the same nine simulators with the lab's flags for some kinds and mine for the rest. i5_gap.py <book>, then i5_gap.py all."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; sys.path.insert(0, str(V)); sys.dont_write_bytecode = True
from i_util import mask
A = pd.read_parquet(H / "data/my_idx_flags.parquet"); G = pd.read_parquet(V / "data/idx_flags.parquet")
key = lambda f, k: set(zip(f[f.kind == k].code, f[f.kind == k].d0))
if sys.argv[1] == "all":
    for k in ("dirsell", "join", "leave"):
        a, g = key(A, k), key(G, k); print(k, "only mine", len(a - g), pd.Series([d.year for _, d in a - g]).value_counts().sort_index().to_dict(), sorted((c, str(d.date())) for c, d in a - g if d.year >= 2025)[:24], "| only lab", sorted((c, str(d.date())) for c, d in g - a))
    R = {p.stem[3:]: pd.read_parquet(p)["2022":] for p in sorted((H / "data").glob("i5_*.parquet"))}; P = (sum(R.values()) / len(R)).dropna(); yr = lambda x: {int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)}
    for c in P: d = P[c] - P["base"]; print(f"{c:26s}", yr(P[c]), "t", round(float(d.mean() / d.std() * len(d) ** .5), 2), "2026 by book", {b: round(yr(z[c].dropna())[2026] - yr(z["base"].dropna())[2026], 1) for b, z in R.items()})
    sys.exit()
import idx_books as B
b = sys.argv[1]; days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year
lab = {int(y): [(w.split()[0], int(w.split()[1]) if " " in w else (60 if w not in ("hasE", "msciout") else 0)) for w in v] for y, v in json.load(open(V / "data/roll_picks.json")).items()}; my = {int(y): [tuple(w) for w in v] for y, v in json.load(open(H / "data/my_idx_picks.json"))["picks"].items()}
def roll(F, P):
    o = np.zeros((len(days), len(names)), bool)
    for y, L in P.items(): o[yr == y] = mask(F, days, names, L)[yr == y]
    return o
mix = lambda ks: pd.concat([G[G.kind.isin(ks)], A[~A.kind.isin(ks)]])
Q = {"base": f(), "lab flags, lab picks": f(roll(G, lab), True), "my picks, lab flags": f(roll(G, my), True), "lab picks, my flags": f(roll(A, lab), True), "lab picks, my dirsell": f(roll(pd.concat([G[G.kind != "dirsell"], A[A.kind == "dirsell"]]), lab), True), "lab picks, my join+leave": f(roll(pd.concat([G[~G.kind.isin(["join", "leave"])], A[A.kind.isin(["join", "leave"])]]), lab), True)}
pd.DataFrame(Q).to_parquet(H / f"data/i5_{b}.parquet"); print(b, "done")
