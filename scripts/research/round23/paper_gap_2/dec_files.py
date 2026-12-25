"""December 2026 in the reviewed files themselves (where they reach it), against the same number of days before."""
import env, numpy as np, pandas as pd
import accounts as ac
R = ac.load(); rows = []
for k, r in R.items():
    d = r["2026-12-01":]; 
    if len(d) < 10: continue
    v = r[r.index < "2026-12-01"].asfreq("D").fillna(0); n = (d.index[-1] - d.index[0]).days + 1; w = np.expm1(np.log1p(v).rolling(n).sum()).dropna(); x = (1 + d).prod() - 1
    rows.append((k, n, 100 * x, 100 * w.mean(), 100 * w.std(), 100 * (w < x).mean()))
t = pd.DataFrame(rows, columns=["book", "days", "december", "usual", "sd", "pct"]).sort_values("pct"); print(t.round(1).to_csv(sep=" ", index=False))
for g, m in (("coins", t.book.str.startswith("crypto")), ("stocks", ~t.book.str.startswith("crypto"))): print(g, m.sum(), "in profit", (t[m].december > 0).sum(), "mean z %.2f" % ((t[m].december - 0) / t[m].sd).mean(), "expected z %.2f" % (t[m].usual / t[m].sd).mean())
