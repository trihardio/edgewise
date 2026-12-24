"""Corrected director sales: the lab's, plus the filings it missed whose only lines are sales (no repo, gift, pay plan, broker). Joiners and leavers to December 2026. Lab's and my yearly picks. i8_fix.py <book>, then all."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; R20 = H.parents[1] / "round20"; sys.path.insert(0, str(V)); sys.dont_write_bytecode = True
from i_util import mask
A = pd.read_parquet(H / "data/my_idx_flags.parquet"); G = pd.read_parquet(V / "data/idx_flags.parquet")
x = pd.read_parquet(R20 / "idx_ownership/data/lk/parsed.parquet"); x["d0"] = x.t.dt.normalize() + pd.to_timedelta((x.t.dt.hour >= 16).astype(int), "D"); s = x[(x.types == "Penjualan") & (x.insider == "Ya") & (x.n1 < x.n0)]; ok = set(zip(s.code, s.d0))
D = A[A.kind == "dirsell"]; g = set(zip(*[G[G.kind == "dirsell"][k] for k in ("code", "d0")])); D = D[[k in ok and k not in g for k in zip(D.code, D.d0)]]
F = pd.concat([G[~G.kind.isin(["join", "leave"])], A[A.kind.isin(["join", "leave"])], D])
if sys.argv[1] == "all":
    print("real sales the lab missed", len(D), D.code.value_counts().to_dict()); R = {p.stem[3:]: pd.read_parquet(p)["2022":] for p in sorted((H / "data").glob("i8_*.parquet"))}
    P = (sum(R.values()) / len(R)).dropna(); Q = (sum(z for b, z in R.items() if b != "leaders5") / 8).dropna(); S = lambda x: (round(float(100 * ((1 + x).prod() ** (242 / len(x)) - 1)), 1), round(float(x.mean() / x.std() * 242 ** .5), 2), round(float(100 * (1 - (e := (1 + x).cumprod()) / np.maximum(e.cummax(), 1)).max()), 1)); yr = lambda x: {int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)}
    for n, T in (("nine books", P), ("without Leaders five", Q)):
        for c in T: d = T[c] - T["base 2x" if "2x" in c else "base"]; print(n, "|", c, S(T[c]), yr(T[c]), "t", round(float(d.mean() / max(d.std(), 1e-12) * len(d) ** .5), 2))
    P["lab picks"].rename("ret").rename_axis("date").to_csv(H / "returns_idx_nine_books_corrected.csv"); sys.exit()
import idx_books as B
b = sys.argv[1]; days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); yr = days.year
lab = {int(y): [(w.split()[0], int(w.split()[1]) if " " in w else (60 if w not in ("hasE", "msciout") else 0)) for w in v] for y, v in json.load(open(V / "data/roll_picks.json")).items()}; my = {int(y): [tuple(w) for w in v] for y, v in json.load(open(H / "data/my_idx_picks.json"))["picks"].items()}
def roll(P):
    o = np.zeros((len(days), len(names)), bool)
    for y, L in P.items(): o[yr == y] = mask(F, days, names, L)[yr == y]
    return o
m, n = roll(lab), roll(my); pd.DataFrame({"base": f(), "base 2x": f(cost=2.), "lab picks": f(m, True), "my picks": f(n, True), "lab picks 2x": f(m, True, cost=2.), "fixed": f(mask(F, days, names, [("dirsell", 60), ("letE", 60), ("hasE", 0), ("join", 60), ("msciout", 0)]), True)}).to_parquet(H / f"data/i8_{b}.parquet"); print(b, "done")
