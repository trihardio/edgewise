"""Year-High Leaders: the lab's volume limit (a Rp 100 million account that never grows) against one that compounds, and the gap to the lab by day."""
import numpy as np, pandas as pd
from yhl import *
s, ex = signals(); L = pd.read_csv(H.parent / "rule_files/returns_year_high_leaders_yaml.csv", index_col=0, parse_dates=True).ret
def go(n, **k):
    k = {"start": "2013-01-02", **k}; M = pd.concat([run(s, ex, seed=i, **k) for i in range(9)], axis=1); a = M.mean(axis=1); q = stats(a); each = sorted(float(stats(M[c])["cagr"]) for c in M); med = M.iloc[:, int(np.argsort([stats(M[c])["cagr"] for c in M])[4])]
    print(f"{n:46s} median {each[4]} of {each[0]}..{each[-1]} | mean sharpe {q['sharpe']} fall {q['dd']} | median account {stats(med)} | corr with lab file {a.corr(L):.2f}", flush=True); return a, med
go("Rp 100m, compounding, 5% of volume"); a, med = go("Rp 100m, volume limit at a constant 100m", const=True); print({k: float(v) for k, v in years(a).items()})
for q in (3e8, 1e9, 5e9): go(f"constant account of Rp {q / 1e6:.0f}m", eq0=q, const=True)
go("no volume limit", cap=1e9); go("Rp 100m, started 2022", start="2022-01-03"); go("Rp 1bn, started 2022", start="2022-01-03", eq0=1e9); go("Rp 100m const, double costs", const=True, cost=2.)
