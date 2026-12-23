"""Rolling chain on q1's books: each year from 2014 on takes the k best Sharpe versions of all earlier years. 2010-2020-01 are Yahoo survivors, from 2020-07 the exchange's own files with dead names."""
import numpy as np, pandas as pd, panel, lib
a, b = (pd.read_parquet(panel.D / f"q1_{e}.parquet").astype(float) for e in ("old", "new")); a = a[a.index < "2020-01-31"]; both = [c for c in b if c in a and c.count("|") == 3]; one = [c for c in both if c.endswith("|1")]; two = [c[:-1] + "2" for c in one]
A = pd.concat([a[both], b[both]]); f = lambda r: (lambda s: f"{s['cagr']:5.1f} sh {s['sh']:.2f} dd {s['dd']:.0f} " + " ".join(f"{str(y)[2:]}:{v}" for y, v in s["yr"].items()))(lib.stat(r))
for era, y0 in (("2014-26", 2014), ("2021-26", 2021)):
    for k in (1, 3, 8):
        o, o2, pk = [], [], {}
        for y in range(y0, 2027):
            h = A.loc[:f"{y-1}-12-31", one].fillna(0); t = list((h.mean() / h.std()).nlargest(k).index); pk[y] = t[0]; o.append(A.loc[str(y), t].mean(axis=1)); o2.append(A.loc[str(y), [c[:-1] + "2" for c in t]].mean(axis=1))
        r, r2 = pd.concat(o), pd.concat(o2); print(era, "best", k, "|", f(r)); print("     2x cost |", f(r2)); lib.log("chain", f"q2 {era} best {k}", "quarter opener", f(r)[:40])
        w = r[r.index.year != max(lib.stat(r)["yr"], key=lib.stat(r)["yr"].get)]; print("     without best year", lib.stat(w)["cagr"]); 
        if k == 3: r.rename("ret").rename_axis("date").to_csv(panel.H / f"out/q2_{era}.csv"); print("     picks", pk)
