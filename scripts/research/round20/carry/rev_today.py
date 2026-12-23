"""What the reverse book would open on the last day of the data: coin, yesterday's funding, borrow rate, loan limit."""
import numpy as np, pandas as pd, eng as E, rev2 as R, rev4
R.okx(); q = pd.read_csv(E.D / "okx_quota.csv").set_index("coin").usd; M = rev4.open_market(); B = rev4.arrays(M); s = R.sig(B, ("okx",), 1); d = E.IDX.get_indexer([pd.Timestamp("2026-12-21", tz="UTC")])[0]
e = s[d] * 5 - 2 * (B["cost"] + 3.7e-3) - .01 - R.tb[d] * B["cap"] * 5; o = np.argsort(-np.nan_to_num(e, nan=-9))[:8]
print("21 Dec 2026: coin, funding received less borrow %/day, edge over 5 days after costs %, may open, loan limit $"); print([(str(B["coin"][j]), round(float(s[d, j]) * 100, 2), round(float(e[j]) * 100, 2), bool(B["ok"][d, j]), round(float(q.get(B["coin"][j], 0)))) for j in o])
