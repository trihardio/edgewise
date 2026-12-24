"""OKX loan-rate pages that are missing on disk although the coin already paid negative funding by then (known at the time). Fetches them: data no lab has used."""
import time
import requests
from pathlib import Path
import numpy as np, pandas as pd
from c1_util import bare
H = Path(__file__).resolve().parent; RS = H.parents[1]; Z = np.load(RS / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True)
C = [str(c) for c in Z["coins"]]; g = pd.DatetimeIndex(Z["grid"]); F = pd.DataFrame(np.nan_to_num(Z["F"]), g).groupby(g.floor("D")).sum(); F.columns = C
m = np.maximum(F.rolling(14, min_periods=11).mean(), F.rolling(3).mean())["2024-06":"2026-12-22"]          # through day D itself
W = np.load(RS / "round20/review_insider_crypto/data/my_weights.npz")["W"]; W = pd.DataFrame(W, pd.DatetimeIndex(Z["days"]), C).reindex(m.index).fillna(0)
K = pd.read_pickle(H / "data/flags.pkl")["B"].reindex(m.index); long_ = W[::-1].rolling(3, min_periods=1).max()[::-1] > 0
X = (m < -5e-4) & K.isna() & long_; t0 = pd.Timestamp("2024-06-01"); O = H / "data/borrow_new.parquet"; R = []; n = 0; none = set()
need = sorted({(bare(c), int((d - t0).days // 8)) for c in C for d in X.index[X[c]]}); print("coin-days missing", int(X.sum().sum()), "pages", len(need), "coins", len({c for c, _ in need}), flush=True)
a = time.time(); empty = {}
for c, k in need:
    if empty.get(c, 0) >= 3: continue
    ts = int((t0 + pd.Timedelta(days=8 * k + 4.2)).timestamp() * 1000)
    for tr in range(3):
        try:
            z = requests.get("https://www.okx.com/api/v5/finance/savings/lending-rate-history", params=dict(ccy=c, limit=100, after=ts), timeout=20).json().get("data", []); break
        except Exception as e: z = None; time.sleep(2)
    if not z: empty[c] = empty.get(c, 0) + 1
    else: empty[c] = -99; R += [(c, int(x["ts"]), float(x["lendingRate"])) for x in z]
    n += 1; time.sleep(.17)
    if n % 200 == 0: print(n, len(R), round(time.time() - a), flush=True); pd.DataFrame(R, columns=["c", "t", "lend"]).drop_duplicates(["c", "t"]).to_parquet(O)
    if time.time() - a > 1100: print("time limit", n, "of", len(need)); break
x = pd.DataFrame(R, columns=["c", "t", "lend"]).drop_duplicates(["c", "t"]); x.to_parquet(O); print("done", len(x), x.c.nunique(), "never lent", sum(v >= 3 for v in empty.values()))
