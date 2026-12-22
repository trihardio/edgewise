"""Closing figures for the report, and the two rebuilt series."""
from cross import *
import sim as Q
g = load("a")[1]; f = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).ret
def c(r): return round(100 * ((1 + r).prod() ** (242 / len(r)) - 1), 1)
for lab_, cl in (("WIN", "neural_rank_book"), ("MOON", "neural_three")):
    r = f(ME / f"data/plan_{lab_}_fin.csv"); r = r[r.index.year >= 2011]; r.rename("ret").rename_axis("date").to_csv(ME / f"returns_rebuilt_{cl}.csv"); l = f(LAB / f"returns_{cl}.csv")
    for n, q in (("rebuilt", r), ("lab", l)):
        w = q.resample("QE").apply(lambda v: (1 + v).prod() - 1); rng = np.random.default_rng(1); z = q.to_numpy(); bl = 21; k = rng.integers(0, len(z) - bl, (2000, 1210 // bl + 1)); p = np.cumprod(1 + z[(k[:, :, None] + np.arange(bl)).reshape(2000, -1)[:, :1210]], 1); d = (p / np.maximum.accumulate(p, 1)).min(1)
        print(lab_, n, "a year", c(q), "no 2021/25", c(q[~q.index.year.isin([2021, 2025])]), "2011-19", c(q[q.index.year < 2020]), "2020-26", c(q[q.index.year >= 2020]), "Dec 26", round(100 * ((1 + q["2026-12"]).prod() - 1), 1), "chance of -50% in 5y", round(100 * (d < .5).mean(), 1), "corr lab", round(q.corr(l), 2))
S = lab()
sim(S, g); print("lab scores, held at 21 Dec:", Q.HELD); sim(S, g, n=3, keep=12, use_gate=False); print("three:", Q.HELD)
x = S[-1]; o = np.argsort(-np.nan_to_num(x, nan=-1))[:10]; print("top ten now", [str(names[k]) for k in o]); m = load("p")[0][-1]; print("overlap of my top 40 with theirs", len(set(np.argsort(-np.nan_to_num(m, nan=-1))[:40]) & set(np.argsort(-np.nan_to_num(x, nan=-1))[:40])))
