"""The five settings of every year, and the five for 2027 (all days to 30 November 2026)."""
from swap4 import *
a = ev(pd.read_parquet(D / "reopen_raw.parquet")); A = mat(a); a0 = np.flatnonzero(YR == 2020)[0] + 60; _, pk = roll(A, 2022, 5, a0); s = A[:, a0:].mean(1) / (A[:, a0:].std(1) + 1e-9); pk[2027] = np.argsort(-s)[:5].tolist()
for y, p in pk.items(): print(y, [G[j] for j in p])
f = pd.read_csv(HERE / "returns_reopen_fade.csv"); print(len(f), f.date.min(), f.date.max(), "same as a new run:", bool(np.allclose(roll(A, 2022, 5, a0)[0], f.ret)))
