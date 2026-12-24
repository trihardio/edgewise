"""What a resting order did in every 4-hour step from 2022, per coin: post 15 minutes after the step opens at that moment's price, filled only if a later 15-minute bar trades through it
(1 bp on majors, 5 bp on others). Saves the post price and the window's close against the step's open, and the two fill flags. Rule copied from round19/flowbook/maker.py."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
HARD = float(sys.argv[1]) if len(sys.argv) > 1 else 1.          # how many times deeper the bar must trade through the order
ME = Path(__file__).resolve().parent; B = ME.parents[1] / "round16/p2_data/binance/15m"; S = pd.read_csv(ME / "data/syms.csv").s.tolist(); MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
T = pd.date_range("2022-01-01", "2026-11-30 20:00", freq="4h"); n = len(T); O = {k: np.full((n, len(S)), np.nan, np.float32) for k in ("post", "end", "fb", "fs")}; t0 = T[0]
for j, s in enumerate(S):
    f = B / f"{s}.parquet"
    if not f.exists(): continue
    d = pd.read_parquet(f, columns=["open", "high", "low", "close"]); d.index = d.index.tz_localize(None) if d.index.tz else d.index; d = d["2022":"2026-11-30"]
    if d.empty: continue
    m = ((d.index - t0).total_seconds().to_numpy() // 900).astype(int); C = np.full((n * 16, 4), np.nan, np.float32); C[m] = d.to_numpy(np.float32); C = C.reshape(n, 16, 4); o, p0 = C[:, 0, 0], C[:, 1, 0]; pen = HARD * (1e-4 if s in MAJ else 5e-4)
    with np.errstate(all="ignore"):
        lo, hi = np.fmin.reduce(C[:, 1:, 2], 1), np.fmax.reduce(C[:, 1:, 1], 1); O["post"][:, j] = p0 / o - 1; O["end"][:, j] = C[:, 15, 3] / o - 1; ok = np.isfinite(p0) & np.isfinite(lo)
        O["fb"][:, j] = np.where(ok, lo < p0 * (1 - pen), np.nan); O["fs"][:, j] = np.where(ok, hi > p0 * (1 + pen), np.nan)
np.savez(ME / f"data/maker4{'' if HARD == 1 else '_hard'}.npz", **O); print("fills buy", np.nanmean(O["fb"]).round(3), "sell", np.nanmean(O["fs"]).round(3), "have", int(np.isfinite(O["fb"]).sum()), "of prices", int(np.isfinite(O["post"]).sum()))
