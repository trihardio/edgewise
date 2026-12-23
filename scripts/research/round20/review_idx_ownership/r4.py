"""Wide grid per world: start session (every 5th) x hold x rank x names, so the rolling choice also has to find the start day and the length."""
from core import *
A, Z = (("2010-12-01", "2020-12-01") if YAHOO else ("2021-01-01", "2026-12-01")); w = "yahoo" if YAHOO else "exch"
I0 = [q for q in QS if pd.Timestamp(A) <= DAYS[q] <= pd.Timestamp(Z) and q >= 241]; G = {}
for off in range(0, 60, 5):
    R = {}
    for q in I0:
        i = q - 1 + off
        if i >= len(DAYS) - 1: continue
        for k in ("mom", "val+mom", "fib+mom"): R.setdefault(k, []).append((i, list(score(i, k).index[:20])))
    for k in R:
        for h in (5, 10, 15, 20):
            for n in (10, 20): G[f"{k}|{off}|{h}|{n}"] = run(R[k], hold=h, n=n)[0].astype("float32")
pd.DataFrame(G).to_parquet(D / f"g288_{w}.parquet"); print(w, len(G), len(I0))
