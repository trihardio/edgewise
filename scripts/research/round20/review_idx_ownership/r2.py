"""24 books in one world: 3 ranks x 4 parts of the quarter x 10 or 20 names. Also the quarter-offset scan and the market in the same windows."""
import sys; from core import *
A, Z = (("2010-12-01", "2020-12-01") if YAHOO else ("2020-12-01", "2026-12-01")); w = "yahoo" if YAHOO else "exch"
B = {}; I0 = [q for q in QS if pd.Timestamp(A) <= DAYS[q] <= pd.Timestamp(Z) and q >= 241]
if not YAHOO: I0 = [q for q in I0 if DAYS[q] >= pd.Timestamp("2021-01-01")]
S = {}
def sc(i, k):
    if (i, k) not in S: S[i, k] = list(score(i, k).index[:20])
    return S[i, k]
for k in ("mom", "val+mom", "fib+mom"):
    for part in range(4):
        E = [(q - 1 + 15 * part, sc(q - 1 + 15 * part, k)) for q in I0 if q - 1 + 15 * part < len(DAYS) - 1]
        for n in (10, 20): B[f"{k}|{part}|{n}"] = run(E, n=n)[0]
B = pd.DataFrame(B); B.to_parquet(D / f"b24_{w}.parquet")
a0, z0 = str(DAYS[I0[0]].date()), str(DAYS[-1].date()); print(w, len(I0), a0, z0)
for c in B: s = stats(B[c], a0, z0); print(c, s["cagr"], s["sh"], s["dd"], list(s["yrs"].values()))
# market in the same windows: all liquid names equal weight, day average to day average, no costs
for q in I0:
    pass
R = []
for q in I0:
    for part in range(4):
        i = q - 1 + 15 * part
        if i + 16 >= len(DAYS): continue
        u = universe(i); g = ((VW * (TI / C)).iloc[i + 16] / (VW * (TI / C)).iloc[i + 1] - 1)[u].replace([np.inf, -np.inf], np.nan)
        t = {k: g.reindex(sc(i, k)[:10]).mean() for k in ("mom", "val+mom", "fib+mom")}
        R.append(dict(q=str(DAYS[q].date()), part=part, n=len(u), mkt=g.mean(), med=g.median(), **t))
R = pd.DataFrame(R); R.to_csv(D / f"windows_{w}.csv", index=False); g = R.groupby("part")
T = lambda s: s.mean() / s.std() * len(s) ** .5
for p, x in g: print(p, len(x), "n", int(x.n.median()), "mkt %.2f t%.1f" % (x.mkt.mean() * 100, T(x.mkt)), *["%s %.2f t%.1f xs %.2f t%.1f" % (k, x[k].mean() * 100, T(x[k]), (x[k] - x.mkt).mean() * 100, T(x[k] - x.mkt)) for k in ("mom", "val+mom", "fib+mom")])
