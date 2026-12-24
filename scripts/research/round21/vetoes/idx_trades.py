"""Every position of one book as the book itself trades it (no veto): book, code, buy (session whose open or average filled it), sell, w (share of the account). idx_trades.py <book>"""
import sys, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
import idx_books as B
from idx_books import R19, R20, START, ME
b = sys.argv[1]; days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); names = [str(n)[-4:] for n in names]; out = []
if b.startswith("leaders"):
    s = sys.modules["mysim"]; T = []; kw = dict(slots=5, pyr=1) if b == "leaders5" else {}; s.run(start=START, trades=T, **kw); out = [(c[-4:], a, z, w) for a, z, c, r, p, w in T]
elif b.startswith("neural"):
    s = sys.modules["sim"]; T = []; g0 = s.sim
    def g(*a, **k): return g0(*a, log=T, **k)
    s.sim = g; f(); s.sim = g0; n = 3 if b == "neural3" else 10; out = [(c[-4:], a, z, 1 / n) for a, z, c, r, w in T]
elif b == "vote":
    r = sys.modules["run2"]; D = r.load(); S = r.Sim(D); W = np.load(R20 / "review_idx_improve/data/final_W.npz")["W"].astype("float64"); H = S.account(days.searchsorted(pd.Timestamp(START)) + 1, W, r.rates(days))["H"]
    for j in range(H.shape[1]):
        h = H[:, j] > .003; e = np.flatnonzero(np.diff(np.r_[0, h.astype(int), 0]))
        for a, z in zip(e[::2], e[1::2]): out.append((names[j], days[a], days[min(z, len(days) - 1)], float(H[a:z, j].mean())))
elif b in ("trend", "rescue"):
    s = sys.modules["stress"]; g0 = s.run; I = []                      # replay fixed() and read each version's own trades in the years it was picked
    D = s.load("splice"); P = s.chain(pd.read_parquet(s.ME / f"data/grid_{'rescue' if b == 'rescue' else 'splice'}.parquet"))[1]; d = pd.DatetimeIndex(D["days"])
    def g(D_, F_, v, t1, **k): z = g0(D_, F_, v, t1, **k); I.append(("|".join(map(str, v)), v[1], z[2].copy())); return z
    s.run = g; f(); s.run = g0
    for v, K, T in I:
        for y, p in P.items():
            if v in p and y >= 2021:
                for i, a, z, r, _ in T:
                    if d[int(a)].year == y or (d[int(a)].year < y <= d[int(z)].year): out.append((names[int(i)], max(d[int(a)], pd.Timestamp(f"{y}-01-01")), min(d[int(z)], pd.Timestamp(f"{y}-12-31")), 1 / K / 5))
elif b == "opener":
    s = sys.modules["core"]; s.run0 = s.run; keep = []
    def g(*a, **k): z = s.run0(*a, **k); keep.append(z[1]); return z
    s.run = g; f(); out = [(q.code, q.buy, q.sell, q.w) for q in keep[0].itertuples()]
elif b == "events":
    s = sys.modules["idx"]; s.b0 = s.book; keep = []
    def g(*a, **k): z = s.b0(*a, **k); keep.append(z[1]); return z
    s.book = g; f(); ix = days; out = [(q.code, ix[q.i], ix[q.o], .05) for q in keep[0].itertuples()]
T = pd.DataFrame(out, columns=["code", "buy", "sell", "w"]); T = T[T.sell >= "2021-01-01"]; T.insert(0, "book", b); T.to_parquet(ME / f"data/tr_{b}.parquet"); print(b, len(T), T.buy.min(), T.sell.max(), "mean weight", round(T.w.mean(), 3), "stocks", T.code.nunique())
