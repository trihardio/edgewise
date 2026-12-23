"""Which facts go with which book's next week? Rank correlations of the 7-day forward book return with the fact, by period."""
import numpy as np, pandas as pd
from lib import *
R = books(); F = pd.read_parquet(D / "facts.parquet")
for n in NM: print(f"{n:7}", {k: round(v, 2) for k, v in stat(R[n]["2022":"2026-11-30"]).items()}, "from", R[n].first_valid_index().date(), "to", R[n].last_valid_index().date(), years(R[n].dropna()))
print(R["2022":"2026-11-30"].rolling(7).sum().iloc[::7].corr().round(2).to_string())
R7 = R.rolling(7).sum().shift(-7)                 # days d+1..d+7 for a fact known at the close of d
z = R["2022":"2026-11"].std(); mix = (R / z).mean(axis=1).where(R["flow"].notna()); R7["MIX"] = mix.rolling(7).sum().shift(-7)
ix = pd.date_range("2022-01-01", "2026-11-22", freq="7D")
a, b = ix[ix < "2024-07-01"], ix[ix >= "2024-07-01"]
def rc(i): return F.loc[i].rank().apply(lambda f: R7.loc[i].rank().corrwith(f))
A, B, T = rc(a), rc(b), rc(ix)
print("weeks", len(a), len(b)); print("ALL x100"); print((100 * T).round(0).astype(int).to_string())
print("same sign in both halves and |rho|>.1 overall:")
for f in F:
    for n in T.index: pass
for f in T.columns:
    for n in T.index:
        if A.loc[n, f] * B.loc[n, f] > 0 and abs(T.loc[n, f]) > .1: print(f"  {n:6} {f:12} {A.loc[n, f]:+.2f} {B.loc[n, f]:+.2f}")
print("corr between first-half and second-half maps:", round(np.corrcoef(A.to_numpy().ravel(), B.to_numpy().ravel())[0, 1], 2))
