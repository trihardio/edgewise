"""Rolling proof: each January pick from the 108 versions on all earlier days (spot 2018-06/2020, perps after), trade the next year."""
from common import *
import trades_book as T
import sys
Z = sys.argv[1] if len(sys.argv) > 1 else ""
S, P = pd.read_pickle(DATA / f"grid_spot{Z}.pkl"), pd.read_pickle(DATA / f"grid_perp{Z}.pkl")
M = pd.concat([S["2018-01-01":"2020-06-30"], P["2020-07-01":]])
A = M.xs(1, axis=1, level=4); A2 = M.xs(2, axis=1, level=4)
out = {}
for k in (1, 5, 10, 27, 108):
    r, r2 = [], []
    for y in range(2019, 2027):
        p = A[A.index.year < y]; s = p.mean() / p.std(); b = s.nlargest(k).index; r.append(A[b][A.index.year == y].mean(axis=1)); r2.append(A2[b][A.index.year == y].mean(axis=1))
        if k == 1: print(y, tuple(int(v) for v in b[0]), end=" ")
    r, r2 = pd.concat(r), pd.concat(r2); out[k] = r; s = T.stat(r, "2019"); s5 = T.stat(r, "2022")
    print("\n" * (k == 1) + f"top {k:3d}: CAGR {s['cagr']:.1f} SR {s['sr']:.2f} DD {s['dd']:.1f} | {s['yrs']} | 2x SR {T.stat(r2,'2019')['sr']:.2f} CAGR {T.stat(r2,'2019')['cagr']:.1f} | from 2022 SR {s5['sr']:.2f} CAGR {s5['cagr']:.1f}")
pd.DataFrame(out).to_pickle(DATA / f"chain{Z}.pkl")
