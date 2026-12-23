"""The five settings each fade would hold in 2027 (chosen on everything to 21 December 2026)."""
from fades import *
a0 = np.flatnonzero(YR == 2020)[0] + 150
for nm, z, kind, G, w in (("upgrade", pd.read_parquet(D / "up_all.parquet"), "up", GU, .25), ("prize", CF.table(), "pr", GP, .15)):
    A = mat(z, kind, w)[:, a0:]; s = A.mean(1) / A.std(1) * 365 ** .5; q = np.argsort(-s)[:5]; print(nm, [(G[i], round(float(s[i]), 2)) for i in q])
