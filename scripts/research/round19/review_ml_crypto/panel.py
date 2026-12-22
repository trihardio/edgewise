"""Shared panel: day t row = known at 24:00 UTC of t. ret[t] = open t to open t+1, less nothing. fund[t] = paid during t."""
import os
import numpy as np, pandas as pd
F = "./scripts/research/round19/review_flowbook/data/"
D = "data/"
if os.environ.get("EXT"): F = D = "data/ext/"      # panels extended to 2026-12-21
def rd(k, d=F): return pd.read_parquet(f"{d}{k}.parquet")
C = rd("close"); days, coins = C.index, C.columns
O = rd("open"); QV = rd("qv")
# coins with no December bars fetched (rank > 420) simply end on 30 November
def al(x): return x.reindex(index=days, columns=coins)
# open-to-open return; the last traded day ends at its last close (that is where a dead coin is closed out)
RET = (O.shift(-1) / O - 1).where(O.shift(-1).notna(), C / O - 1).astype("float32")
FUND = al(rd("fpnl")).fillna(0).astype("float32")
AGE = C.notna().cumsum()
MQV = QV.rolling(30, min_periods=20).median()
OK = (AGE >= 30) & (MQV >= 1e6) & C.notna()
RANK = MQV.where(OK).rank(axis=1, ascending=False, method="first")
MAJ = {"BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"}
COST = np.array([0.0007 if c in MAJ else 0.0015 for c in coins], "float32")
