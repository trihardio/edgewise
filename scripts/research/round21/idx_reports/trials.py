"""trials.csv: every version tried in this lab, with its 2023-2026 result."""
import numpy as np, pandas as pd
import book as B
L = B.L; rows = []
for f in ("family_2026", "family2_2026", "family3", "family4", "family5"):
    F = pd.read_parquet(B.D / f"{f}.parquet").astype("float64")["2023":]
    for c in F:
        if not c.startswith("RANDOM"): s = L.st(F[c]); rows.append((f.replace("_2026", ""), c, s["cagr"], s["sh"], s["dd"]))
o = pd.read_csv(B.D / "overlay.csv")
for r in o.itertuples(): rows.append(("overlay", f"{r.book} {r.fact} {r.kind} {r.q} (difference, 2020-06 on)", round(r.d_cagr, 1), round(r.d_sharpe, 2), round(r.d_dd, 1)))
for n in ("profit", "sales and margin", "cash", "level and price", "balance"): rows += [("parts", f"{n} only", None, None, None), ("parts", f"without {n}", None, None, None)]
rows += [("parts", "price facts only", None, None, None), ("dividend notice", "buy the notice, sell at cum date, six yield bands", None, None, None)]
rows += [("family5 on start days 1 to 4", f"start day {o}, rule {i + 1} of 96 (not saved one by one; summary in data/job12.log)", None, None, None) for o in range(1, 5) for i in range(96)]
d = pd.DataFrame(rows, columns="family version cagr_2023_26 sharpe max_dd".split()); d.to_csv(B.ME / "trials.csv", index=False); print(len(d), d.groupby("family").agg(n=("version", "size"), median_cagr=("cagr_2023_26", "median"), median_sharpe=("sharpe", "median")).round(2))
