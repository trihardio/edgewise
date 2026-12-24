"""My yearly choice of Jakarta flags: every base trade (as the reviewers' simulators traded it) that a flag would have cut; what the cut part earned against the book over the same sessions. Each January: flags and windows with 8+ finished cases and t above 1."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; sys.path.insert(0, str(H.parents[1] / "round20/idx_links")); sys.dont_write_bytecode = True
from ln import load
from i_util import mask
p = load("2020-06-01", keep=("O", "tick", "tr")); days, cols, pos = p["idx"], list(p["cols"]), p["pos"]; O = pd.DataFrame(np.where(p["tr"] & (p["O"] > 0), p["O"], np.nan)).ffill().to_numpy(float); tk = np.nan_to_num(p["tick"])
T = pd.concat([pd.read_parquet(f) for f in sorted((V / "data").glob("tr_*.parquet"))]); T = T[T.code.isin(pos)].copy(); T["a"] = days.searchsorted(T.buy); T["z"] = np.minimum(days.searchsorted(T.sell), len(days) - 1); T["j"] = T.code.map(pos); T = T[T.z > T.a].reset_index(drop=True)
BC = {b: np.cumsum(np.log1p(pd.read_parquet(V / f"data/idxb_{b}.parquet", columns=["base"]).base.reindex(days).fillna(0).to_numpy())) for b in T.book.unique()}
F = pd.read_parquet(H / "data/my_idx_flags.parquet")
def cut(M, T=T):
    o = []
    for q in T.itertuples():
        h = np.flatnonzero(M[max(q.a - 1, 0):q.z - 1, q.j])
        if not len(h): continue
        k = q.a + h[0]; own = O[q.z, q.j] / O[k, q.j] - 1; oth = np.expm1(BC[q.book][q.z - 1] - BC[q.book][k - 1]); c = .004 + 2 * tk[k - 1, q.j] if k > q.a else 0; o.append((q.book, q.code, k, q.z, q.w, own, oth, oth - own - c))
    return pd.DataFrame(o, columns=["book", "code", "k", "z", "w", "own", "oth", "gain"])
def tv(q): u = q.groupby(["code", "k"]).gain.mean(); n = u.index.get_level_values(0).nunique(); return len(u), 100 * u.mean(), u.mean() / u.std() * n ** .5 if len(u) > 2 else 0
WN = [(k, n) for k, ns in {"dirsell": (10, 20, 40, 60, 120), "join": (20, 40, 60, 120, 240), "holdsell": (20, 60), "leave": (20, 60, 120), "letX": (20, 60), "letL": (20, 60), "fca": (20, 60), "mscijoin": (20, 60, 120), "dirbuy": (20, 60), "letE": (60, 240), "hasE": (0,), "msciout": (0,)}.items() for n in ns]
Q = {w: cut(mask(F, days, cols, [w])) for w in WN}; P = {}
for y in range(2022, 2027):
    cy = days.searchsorted(pd.Timestamp(f"{y}-01-01")); P[y] = [w for w, q in Q.items() if len(g := q[q.z < cy]) and (s := tv(g))[0] >= 8 and s[2] > 1]
lab = json.load(open(V / "data/roll_picks.json"))
for y in P: m = {f"{k} {n}".replace(" 0", "") if n == 0 else f"{k} {n}" for k, n in P[y]}; print(y, "mine", sorted(m), "| only lab", sorted(set(lab[str(y)]) - m))
R = np.zeros((len(days), len(cols)), bool)
for y, L in P.items(): m = mask(F, days, cols, L) if L else R * 0; R[days.year == y] = m[days.year == y]
q = cut(R); q = q[q.k >= days.searchsorted(pd.Timestamp("2022-01-01"))]; print("rolling list", tv(q), "stocks", q.code.nunique(), "by year", {int(y): tuple(np.round(tv(g), 1)) for y, g in q.groupby(days[q.k].year)})
c = (q.gain * q.w).groupby(q.code).sum().sort_values(ascending=False); print("stocks that made the gain (sum of weight x gain, points over nine books / 9)", (100 * c.head(8) / 9).round(1).to_dict(), "worst", (100 * c.tail(4) / 9).round(1).to_dict(), "total", round(100 * c.sum() / 9, 1))
json.dump(dict(picks={y: v for y, v in P.items()}, best=list(c.index[:5])), open(H / "data/my_idx_picks.json", "w"))
