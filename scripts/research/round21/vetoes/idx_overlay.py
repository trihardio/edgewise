"""The veto as an overlay: the book keeps trading on paper as before; the account skips or leaves the flagged names and spreads that money over the book's other holdings. Daily difference by book, fixed list and rolling list, against random kills."""
import sys, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
import idx_kill as K
from idx_kill import T0, RB, r, tk, days, cols, kills, table, summ, mask, F, ME, rng
from idx_books import SETS, st
BK = sorted(T0.book.unique()); BASE = {b: pd.read_parquet(ME / f"data/idxb_{b}.parquet", columns=["base"]).base.reindex(days).fillna(0) for b in BK}; CX = {}
def cum(b, j):                                                     # daily gain of 'rest of the book' over stock j
    if (b, j) not in CX: W, s, R = RB[b]; m = s - W[:, j]; CX[b, j] = np.where(m > .02, (R - W[:, j] * r[:, j]) / np.maximum(m, 1e-9), 0) - r[:, j]
    return CX[b, j]
A = [T0[c].values for c in ("book", "z", "j", "w", "a")]
def daily(k, c=1.):
    D = {b: np.zeros(len(days)) for b in BK}
    for i in np.flatnonzero(k >= 0):
        b, z, j, w, a = (x[i] for x in A); D[b][k[i]:z] += w * cum(b, j)[k[i]:z]
        if k[i] > a: D[b][k[i]] -= c * w * (.004 + 2 * tk[k[i] - 1, j])
    return D
def show(n, D, y0="2021"):
    o = []; q = {}
    for b in BK: x = BASE[b][y0:]; y = x + pd.Series(D[b], days)[y0:]; a, z = st(x), st(y); q[b] = y; o.append((z["cagr"] - a["cagr"], z["sh"] - a["sh"], z["dd"] - a["dd"]))
    d = pd.DataFrame({b: pd.Series(D[b], days)[y0:] for b in BK}); m = d.mean(axis=1); return np.array(o), m, q
def rand(k, q):
    kk = np.full(len(T0), -1)
    for (b, y), g in q.groupby(["book", q.d.dt.year]):
        c = np.flatnonzero((T0.book == b).values & (days[T0.a].year == y)); c = c[k[c] < 0]
        if len(c): p = rng.choice(c, min(len(g), len(c)), replace=False); fr = ((g.k - g.a) / (g.z - g.a)).values[:len(p)]; kk[p] = T0.a.values[p] + (fr * (T0.z.values - T0.a.values)[p]).astype(int)
    return kk
if __name__ == "__main__":
    WN = {}
    for kd, ws in {"dirsell": (10, 20, 40, 60, 120), "join": (20, 40, 60, 120, 240), "holdsell": (20, 60), "leave": (20, 60, 120), "letX": (20, 60), "letL": (20, 60), "fca": (20, 60), "mscijoin": (20, 60, 120), "dirbuy": (20, 60), "letE": (60, 240)}.items():
        for w in ws: WN[f"{kd} {w}"] = kills(mask(days, cols, [kd], n=w))
    WN["hasE"] = kills(mask(days, cols, ["hasE"])); WN["msciout"] = kills(mask(days, cols, ["msciout"])); Q = {n: table(k) for n, k in WN.items() if (k >= 0).sum() > 0}
    print("window scan: unique kills, gain, t")
    for n, q in Q.items(): a = summ(q); print(f"  {n:13s} n {a[0]:3d} gain {a[4]:+5.1f} t {a[5]:+.1f}", end=";" if len(q) % 2 else "\n")
    mis = kills(mask(days, cols, SETS["mission"])); lists = {"mission": mis, "E + joiners": kills(mask(days, cols, ["hasE", "letE", "join"])), "dirsell": kills(mask(days, cols, ["dirsell"])), "dirsell 20 + E + joiners": np.where(True, 0, 0)}
    lists["dirsell 20 + E + joiners"] = kills(mask(days, cols, ["dirsell"], n=20) | mask(days, cols, ["hasE", "letE", "join", "msciout"]))
    roll = np.full(len(T0), -1); pk = {}                            # each January: every flag and window with 8+ finished kills and t > 1 so far
    for y in range(2022, 2027):
        cut = pd.Timestamp(f"{y}-01-01"); use = []
        for n, q in Q.items():
            g = q[days[q.z.values] < cut]
            if g.groupby(["code", "k"]).ngroups >= 8 and summ(g)[5] > 1: use.append(n)
        pk[y] = use
        for n in use:
            k = WN[n]; ok = (k >= 0) & (days[np.maximum(k, 0)].year == y); roll = np.where(ok & ((roll < 0) | (k < roll)), k, roll)
    print("\nrolling lists", pk); lists["ROLLING"] = roll; keep = {}
    for n, k in lists.items():
        y0 = "2022" if n == "ROLLING" else "2021"
        q = table(k); D = daily(k); o, m, ret = show(n, D, y0); keep[n] = ret; o2 = show(n, daily(k, 2.), y0)[1]; Z = []
        for _ in range(200): x, mm, _r = show(n, daily(rand(k, q)), y0); Z.append((x[:, 0].mean(), x[:, 1].mean(), mm.sum()))
        Z = np.array(Z); s = summ(q); print(f"== {n}: unique kills {s[0]}, gain a kill {s[4]:+.1f} t {s[5]:+.1f}; mean over 9 books d_cagr {o[:, 0].mean():+.1f} d_sharpe {o[:, 1].mean():+.2f} d_dd {o[:, 2].mean():+.1f}; mean overlay t {m.mean() / m.std() * len(m) ** .5:+.1f}, by year", " ".join(f"{100 * v:+.1f}" for v in m.groupby(m.index.year).sum()), f"; random d_cagr {Z[:, 0].mean():+.1f} (95% {np.percentile(Z[:, 0], 95):+.1f}) real beats {100 * (Z[:, 0] < o[:, 0].mean()).mean():.0f}% / Sharpe {100 * (Z[:, 1] < o[:, 1].mean()).mean():.0f}%")
        print("   by book", {b: f"{x[0]:+.1f}/{x[1]:+.2f}/{x[2]:+.0f}" for b, x in zip(BK, o)}, flush=True)
    pd.concat({n: pd.DataFrame(v) for n, v in keep.items()}, axis=1).to_parquet(ME / "data/idx_overlay.parquet")
