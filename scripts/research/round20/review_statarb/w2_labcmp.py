"""Weekend: the lab's own simulator with the log switched off, next to mine: picks, versions, and what each difference does. Reads only."""
import sys, itertools, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "statarb")); sys.dont_write_bytecode = True
import grid; grid.log = lambda *a, **k: None
import wkd2; wkd2.log = grid.log
ix, P = wkd2.load(); OUT = Path(__file__).parent / "data"
V = {(m, x, e): wkd2.sim(P, ix, x, m, e) for m, x, e in itertools.product(("dev", "rel"), (.015, .02, .03, .04, .06), (46, 56, 61))}
X = pd.DataFrame({k: v[0] for k, v in V.items()}); X = X[X.index.year == 2026]; mo = X.index.month
out = []
for m in range(7, 13):
    tr = X[mo < m]; s = (tr.mean() / tr.std().clip(lower=1e-4) * 365 ** .5).sort_values(ascending=False)
    k = s.index[0]; out.append(X.loc[mo == m, [k]].iloc[:, 0]); yr = {j: round(100 * X.loc[mo == m, [j]].iloc[:, 0].sum(), 1) for j in s.index[:5]}
    print(m, "top5 by past Sharpe", {str(j): round(s[j], 2) for j in s.index[:5]}, "| month result of each", list(yr.values()))
c = pd.concat(out); c = c[c.index < "2026-12-22"]; print("lab sim chain", round(100 * ((1 + c).prod() - 1), 1))
D, TR = pd.read_pickle(OUT / "wk.pkl"); mm = {46: "Sun23", 56: "Mon09", 61: "Mon14"}
r = []
for (m, x, e), v in V.items():
    a = D[(int(m == "rel"), x, mm[e])]; b = v[0].reindex(a.index).fillna(0); h = a.index.month >= 7
    r.append((m, x, e, round(100 * a[h].sum(), 1), round(100 * b[h].sum(), 1), len(TR[(int(m == "rel"), x, mm[e])]), len(v[1]), round(np.corrcoef(a, b)[0, 1], 3)))
print(pd.DataFrame(r, columns="mode x ex mineJulDec labJulDec nmine nlab corr".split()).to_string(index=False))
