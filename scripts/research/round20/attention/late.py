"""Page views read one day late in the US and coin parts (IDX: idx12), whole procedure, versions chosen again. late.py us|coin|sum"""
import sys
mode = sys.argv[1]; sys.argv = [sys.argv[0], "none"]
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent
if mode == "us":
    import us_book as U; X = {}; F = {k: np.vstack([np.full((1, U.n), np.nan, "f4"), x[:-1]]) for k, x in U.F.items()}
    for m, x in U.M.items():
        for q in (.05, .1, .2):
            win = x > 1 - q
            for f, y in F.items():
                z = U.rank(np.where(win, y, np.nan))
                for keep in (.33, .2):
                    if q * keep < .015: continue
                    for H in (5, 21, 63): X[f"{m} {q} {f} {keep} H{H}"] = U.ret(U.weights(z > 1 - keep, H))[0]
    pd.DataFrame(X).astype("f4").to_parquet(ME / "out/us_book_late.parquet")
elif mode == "coin":
    import coin6 as C; C.grid(C.ranks({k: x.shift(1) for k, x in C.RAW.items()})).astype("f4").to_parquet(ME / "out/coin6_late.parquet")
else:
    from combo import *
    x8 = lambda n: nz(pd.read_parquet(ME / f"out/{n}.parquet")).astype("f8"); L = grid_({"idx": ATT["idx"], "coin": pick(x8("coin6_late"), 5, 2022), "us": pick(x8("us_book_late"), 5, 2019)}); print("\n== late")
    for k in ("coin", "us"): show(f"{k}, views a day late", L[k].dropna(), 261, "watched_late")
    show("IDX+coins+US, coins and US a day late", join(L, "iv")[0]["2019-04":], 261, "watched_late")
