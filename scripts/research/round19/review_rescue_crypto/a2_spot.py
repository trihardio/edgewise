"""2017-20 spot ALT/BTC pairs (raw 4h klines, dead pairs in) as USD prices in the same hourly layout; only 4h opens are filled."""
import glob, os
import numpy as np, pandas as pd
from eng import H
T1 = pd.Timestamp("2017-07-01", tz="UTC"); n4 = int((pd.Timestamp("2020-09-01", tz="UTC") - T1) / pd.Timedelta(hours=4)); hh = pd.Timedelta(hours=4)
D = H.parent / "rescue_crypto/data/btcpairs"; STABLE = {"TUSD", "USDC", "PAX", "USDS", "BUSD", "USDT", "WBTC"}
P = [p for p in sorted(glob.glob(str(D / "*BTC.parquet"))) if os.path.basename(p)[:-11] not in STABLE]


def get(p):
    d = pd.read_parquet(p); d.index = pd.DatetimeIndex(d.index); d = d[(d.index.hour % 4 == 0) & (d.volume > 0)]
    g = d.index.to_series().diff() > pd.Timedelta(days=10)                 # a stub bar weeks after the delisting is not tradable
    return d[: np.argmax(g)] if g.any() else d


b = get(D / "BTCUSDT.parquet"); ax = pd.date_range(T1, periods=n4, freq="4h"); B = b.reindex(ax); bc = B.close.ffill(); N = len(P) + 1
O = np.full((n4 * 4, N), np.nan, "f4"); C4 = np.full((n4, N), np.nan, "f4"); QV = np.full((n4 // 6, N), np.nan, "f4"); last = np.zeros(N, int)
O[::4, 0] = B.open; C4[:, 0] = B.close; last[0] = n4 * 4 - 1
for k, p in enumerate(P, 1):
    d = get(p); last[k] = 4 * ax.get_loc(d.index[-1]); d = d.reindex(ax)
    O[::4, k] = d.open * B.open; C4[:, k] = d.close * bc
    i = np.flatnonzero(d.close.notna()); q = (d.quote_volume * bc).fillna(0).to_numpy().reshape(-1, 6).sum(1); q[: i[0] // 6] = np.nan; q[i[-1] // 6 + 1:] = np.nan; QV[:, k] = q
np.savez(H / "data/spot.npz", O=O, C4=C4, QV=QV, F=np.zeros((1, 1), "f4"), last=last); print(N, (last < last[0] - 3000).sum(), "ended early")
