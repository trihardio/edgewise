"""IBKR's public list of today (fee, shares to borrow) joined with the last session of the panel: who can be shorted, and which facts foretell it."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
b = pd.read_csv(D / "ibkr_borrow_20261224.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]
b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); b["av"] = pd.to_numeric(b.AVAILABLE.str.replace(">", ""), errors="coerce"); b["sym"] = b.SYM.str.replace(" ", "-"); b = b.dropna(subset=["fee"]).drop_duplicates("sym")
o = pd.read_parquet(D / "pred_open.parquet", filters=[("d", ">=", pd.Timestamp(2026, 11, 1))]).merge(b[["sym", "fee", "av"]], on="sym", how="left"); print("no IBKR row", o.fee.isna().mean().round(3))
o["free"] = (o.fee < 3) & (o.av * o.c > 1e5); u = o[o.d >= pd.Timestamp(2026, 12, 14)]
for a in (1e7, 5e7, 1e8, 3e8):
    v = u[u.adv >= a].copy(); r = v.groupby("d").pr.rank(method="first"); s = v[r <= 5]; s20 = v[r <= 20]; print(f"adv {a:.0e}: all free {v.free.mean():.2f}; top5 shorts free {s.free.mean():.2f} median fee {s.fee.median():.1f} fee>20 {(s.fee > 20).mean():.2f} av<100k$ {(s.av * s.c < 1e5).mean():.2f}; top20 free {s20.free.mean():.2f} fee>20 {(s20.fee > 20).mean():.2f}")
v = u.copy()
for c in ("atr", "raw", "adv", "r20", "prv"): print(c, v.groupby(pd.qcut(v[c], 6)).free.mean().round(2).tolist(), [f"{q:.3g}" for q in v[c].quantile([1/6, 2/6, .5, 4/6, 5/6])])
