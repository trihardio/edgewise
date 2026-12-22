import numpy as np, pandas as pd, lib as L, rules, warnings; warnings.filterwarnings("ignore")
m, p = L.load(); b = L.Book(m, p); print(len(m), m.cls.value_counts().to_dict())
R = rules.build(b); Y = {}
print(f"{'rule':12s} " + " ".join(f"{a[0]:>6s}" for a in L.PER) + "   all  gross  2x lag1")
for n, f in R.items():
    f = b.norm(f) if n not in ("long",) else f
    y = b.run(f); Y[n] = y
    g = b.run(f, gross=True); print(f"{n:12s} {L.row(y)} {L.sr(y['1980':]):5.2f} {L.sr(g['1980':]):5.2f} {L.sr(b.run(f,k=2)['1980':]):5.2f} {L.sr(b.run(f,lag=1)['1980':]):5.2f}")
pd.DataFrame(Y).to_parquet(L.D / "Y1.parquet")
