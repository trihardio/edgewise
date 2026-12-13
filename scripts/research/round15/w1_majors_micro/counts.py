"""Outcome-blind event counts on DESIGN data (before 2023-01-01) to place thresholds before the prereg. Reads only
features at decision time; no forward return is computed here."""
import numpy as np
import pandas as pd

import lib


def dedupe(mask: pd.Series, gap: int = 60) -> int:
    t = lib.tmin(mask.index[mask.to_numpy()])
    n, last = 0, -10**9
    for m in t:
        if m - last >= gap:
            n, last = n + 1, m
    return n


rows = []
for s in lib.SYMS:
    F = pd.read_parquet(lib.OUT / f"feat_{s}.parquet")
    F = F[F.index < lib.DESIGN_END]
    ok = F["oi_ok"].fillna(False).astype(bool)
    for z in (3, 4, 5):
        for k in (1.0, 1.5, 2.0):
            L = ok & (F.zoi30 <= -z) & (F.ret30 <= -k * F.atr)
            S = ok & (F.zoi30 <= -z) & (F.ret30 >= k * F.atr)
            rows.append({"sym": s, "fam": "F1", "z": z, "k": k, "long": dedupe(L), "short": dedupe(S)})
    for z in (2.0, 2.5, 3.0):
        L = (F.zsh60 <= -z) & (F.ret60 >= 0)
        S = (F.zsh60 >= z) & (F.ret60 <= 0)
        rows.append({"sym": s, "fam": "F2", "z": z, "k": 0, "long": dedupe(L), "short": dedupe(S)})
    up = (F.c > F.rng_hi) & (F.c_prev5 <= F.rng_hi)
    dn = (F.c < F.rng_lo) & (F.c_prev5 >= F.rng_lo)
    rows.append({"sym": s, "fam": "F3 breaks", "z": 0, "k": 0, "long": dedupe(up & ok), "short": dedupe(dn & ok)})
    for z in (1.0, 1.5, 2.0):
        cl = ok & up & (F.zoi60 >= z) & (F.zsh30 >= 1)
        cs = ok & dn & (F.zoi60 >= z) & (F.zsh30 <= -1)
        fs = ok & up & (F.zoi60 <= -z)
        fl = ok & dn & (F.zoi60 <= -z)
        rows.append({"sym": s, "fam": "F3 cont", "z": z, "k": 0, "long": dedupe(cl), "short": dedupe(cs)})
        rows.append({"sym": s, "fam": "F3 fade", "z": z, "k": 0, "long": dedupe(fl), "short": dedupe(fs)})
    rows.append({"sym": s, "fam": "atr_pct_median", "z": 0, "k": 0, "long": round(float(F.atr.median() * 100), 3),
                 "short": round(float((F.atr > 0.0042).mean()), 3)})
    rows.append({"sym": s, "fam": "zoi30 pct<=-3/-4", "z": 0, "k": 0, "long": round(float((F.zoi30 <= -3).mean() * 100), 3),
                 "short": round(float((F.zoi30 <= -4).mean() * 100), 3)})
d = pd.DataFrame(rows)
d.to_csv(lib.OUT / "design_counts.csv", index=False)
print(d.pivot_table(index=["fam", "z", "k"], columns="sym", values=["long", "short"]).to_string())
