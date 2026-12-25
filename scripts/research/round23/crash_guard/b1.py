"""15-minute close, low, high of every Binance perp (dead ones included), 2020 to November 2026, as one bars x coins file each. Bars without a trade: NaN in low and high, last price in close while the coin lives."""
import numpy as np, pyarrow.parquet as pq; from pathlib import Path
H = Path(__file__).resolve().parent; S = H.parents[1] / "round16/p2_data/binance/15m"; D = H / "data"
fs = sorted(S.glob("*.parquet")); names = [f.stem for f in fs]; T0 = np.datetime64("2020-01-01", "us"); T = 2526 * 96; K = len(fs)
tmp = np.lib.format.open_memmap(D / "tmp.npy", "w+", np.float32, (K, 4, T)); tmp[:] = np.nan; last = np.zeros(K, int)
for j, f in enumerate(fs):
    t = pq.read_table(f, columns=["time", "close", "low", "high", "quote_volume"]); i = (t["time"].to_numpy().astype("datetime64[us]") - T0) // np.timedelta64(15, "m"); i = i.astype(int); ok = (i >= 0) & (i < T)
    for k, c in enumerate(("close", "low", "high", "quote_volume")): v = np.full(T, np.nan, np.float32); v[i[ok]] = t[c].to_numpy()[ok]; tmp[j, k] = v
    last[j] = i[ok].max() if ok.any() else -1
    if j % 100 == 0: tmp.flush(); print(j, f.stem, flush=True)
np.save(D / "names.npy", np.array(names)); np.save(D / "last.npy", last)
for k, c in enumerate(("close", "low", "high", "qv")):
    o = np.lib.format.open_memmap(D / f"p15_{c}.npy", "w+", np.float32, (T, K))
    for a in range(0, T, 96 * 365): o[a:a + 96 * 365] = tmp[:, k, a:a + 96 * 365].T
    o.flush(); del o
(D / "tmp.npy").unlink(); print("coins", K, "bars", T, "by year alive", [int((last >= y * 365 * 96).sum()) for y in range(7)])
