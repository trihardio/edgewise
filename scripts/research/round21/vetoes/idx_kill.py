"""Low-noise test. A veto kills a book's trade: never bought if flagged on the evening before, else sold at the next open. What did the killed part earn against the rest of that book, and against other trades of the book killed at random?"""
import sys, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round20/idx_links"))
from ln import load; from idx_flags import mask; from idx_books import SETS
p = load("2020-06-01", keep=("O", "Cf", "R", "tick", "tr")); days, cols, pos = p["idx"], p["cols"], p["pos"]; O = pd.DataFrame(np.where(p["tr"] & (p["O"] > 0), p["O"], np.nan)).ffill().to_numpy(float); r = np.zeros_like(O); r[:-1] = O[1:] / O[:-1] - 1; r = np.nan_to_num(np.clip(r, -.5, .6)); LR = np.vstack([np.zeros((1, O.shape[1])), np.cumsum(np.log1p(r), 0)])   # LR[b]-LR[a] = log return open a to open b
F = pd.read_parquet(ME / "data/idx_flags.parquet"); rng = np.random.default_rng(5); T0 = pd.concat([pd.read_parquet(f) for f in sorted((ME / "data").glob("tr_*.parquet"))]); T0 = T0[T0.code.isin(pos)].copy()
T0["a"] = days.searchsorted(T0.buy); T0["z"] = np.minimum(days.searchsorted(T0.sell), len(days) - 1); T0["j"] = T0.code.map(pos); T0 = T0[T0.z > T0.a].reset_index(drop=True); tk = np.nan_to_num(p["tick"])
RB = {}
for b, g in T0.groupby("book"):                                   # the book's own open-to-open return and weights
    W = np.zeros_like(O)
    for q in g.itertuples(): W[q.a:q.z, q.j] += q.w
    s = W.sum(1); RB[b] = (W, s, (W * r).sum(1))
def kills(M, T=T0):
    """first flagged evening from the day before the buy to two days before the sale"""
    k = np.full(len(T), -1)
    for i, (a, z, j) in enumerate(zip(T.a.values, T.z.values, T.j.values)):
        h = np.flatnonzero(M[max(a - 1, 0):z - 1, j]); k[i] = a + h[0] if len(h) else -1
    return k
def rest(b, k, z, j, w): W, s, R = RB[b]; m = np.maximum(s[k:z] - W[k:z, j], 1e-9); x = np.where(m > .02, (R[k:z] - W[k:z, j] * r[k:z, j]) / m, 0); return np.expm1(np.log1p(np.clip(x, -.5, .5)).sum())
def table(k, T=T0):
    q = T[k >= 0].copy(); q["k"] = k[k >= 0]; q["own"] = np.expm1(LR[q.z, q.j] - LR[q.k, q.j]); q["oth"] = [rest(b, x, z, j, w) for b, x, z, j, w in zip(q.book, q.k, q.z, q.j, q.w)]; q["late"] = q.k > q.a; q["cost"] = np.where(q.late, .004 + 2 * tk[np.maximum(q.k - 1, 0), q.j], 0); q["d"] = days[q.k]; return q
def summ(q, how="own"):
    u = q.groupby(["code", "k"])[["own", "oth", "cost", "late"]].mean()               # one row a stock and date, however many books held it
    x = u.oth - u.own - u.cost; c = pd.Series(x.values).groupby(u.index.get_level_values("code")).mean(); return len(u), 100 * u.own.mean(), 100 * u.own.median(), 100 * u.oth.mean(), 100 * x.mean(), x.mean() / x.std() * len(c) ** .5 if len(x) > 2 else np.nan, u.late.mean()
if __name__ == "__main__":
    all_ = [t for t in sorted(T0.book.unique())]; print("trades", len(T0), T0.groupby("book").size().to_dict()); base = np.expm1(LR[T0.z, T0.j] - LR[T0.a, T0.j]); print("all trades mean %.1f%% median %.1f%%" % (100 * base.mean(), 100 * np.median(base)))
    print("flag: unique kills | what the killed part earned (mean, median) | rest of book meanwhile | gain of the veto after costs, t by stock | random kills of the same trades' books: mean gain, share worse")
    ext = {f"dirsell {n}": (["dirsell"], n) for n in (20, 120)} | {"dirsell big": (["big"], None), "holdsell": (["holdsell"], None), "dirbuy": (["dirbuy"], None)}
    G = F[(F.kind == "dirsell") & (F.w > .05)].copy(); G["kind"] = "big"; FF = pd.concat([F, G])
    for s, (ks, n) in ({s: (k, None) for s, k in SETS.items()} | ext).items():
        k = kills(mask(days, cols, ks, FF, n=n))
        if (k >= 0).sum() < 3: print(f"{s:18s} {int((k >= 0).sum())} kills"); continue
        q = table(k); a = summ(q); Z = []
        for _ in range(200):                                       # random: same book, same year of kill, same share of the life already lived, another trade
            kk = np.full(len(T0), -1); 
            for (b, y), g in q.groupby(["book", q.d.dt.year]):
                c = np.flatnonzero((T0.book == b).values & (days[T0.a].year == y)); c = c[k[c] < 0]
                if len(c) == 0: continue
                pick = rng.choice(c, min(len(g), len(c)), replace=False); fr = ((g.k - g.a) / (g.z - g.a)).values[:len(pick)]; kk[pick] = T0.a.values[pick] + (fr * (T0.z.values - T0.a.values)[pick]).astype(int)
            Z.append(summ(table(kk))[4])
        by = q.groupby([q.d.dt.year]).apply(lambda g: summ(g)[4]).round(1).to_dict(); print(f"{s:18s} n {a[0]:4d} | {a[1]:+6.1f} {a[2]:+6.1f} | {a[3]:+5.1f} | gain {a[4]:+5.1f} t {a[5]:+.1f} late {a[6]:.2f} | random {np.mean(Z):+.1f}, real better than {100 * (np.array(Z) < a[4]).mean():.0f}% | {by}", flush=True); q.to_parquet(ME / f"data/kill_{s.replace(' ', '_').replace('(', '').replace(')', '')}.parquet")
