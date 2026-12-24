"""Chance that the minute average reaches a level before the hour ends, learned on Binance perp minutes 2025-01 to 2026-10 only (no market quote). -> data/touch_tab.npz"""
from lib import *
p = pd.read_parquet(ROOT / "data/cache/round13_crypto/perp_1m/BTCUSDT.parquet", columns=["open", "high", "low", "close"]); p.index = pd.to_datetime(p.index, utc=True).tz_localize(None).astype("datetime64[ns]"); p = p[(p.index >= "2024-12-30") & (p.index < "2026-11-01")]; p = p[~p.index.duplicated()].asfreq("min")
C = np.log(p.close.to_numpy()); m = np.log((p.open + p.high + p.low + p.close).to_numpy() / 4); r = pd.Series(np.diff(C, prepend=np.nan)); s = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5).to_numpy(); print(len(p), "missing", int(np.isnan(C).sum()), p.index[-1])
X = np.r_[0:1:.1, 1:2:.2, 2:4.1:.5]; N = np.array([1, 2, 3, 5, 8, 12, 17, 23, 30, 38, 47, 59]); up = np.zeros((len(N), len(X))); dn = up.copy()
for i, n in enumerate(N):
    W = np.lib.stride_tricks.sliding_window_view(m, n); hi, lo = W.max(1), W.min(1); t = np.arange(1500, len(C) - 61, 7); a = (hi[t + 1] - C[t]) / (s[t] * n ** .5); b = (C[t] - lo[t + 1]) / (s[t] * n ** .5); a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    for k, x in enumerate(X): up[i, k], dn[i, k] = (a >= x).mean(), (b >= x).mean()
np.savez(D / "data/touch_tab.npz", X=X, N=N, up=up, dn=dn); print("n, chance up at 0 .5 1 1.6 2 3 swings, and down"); 
for i, n in enumerate(N): print(n, up[i][[0, 5, 10, 13, 15, 17]].round(3), dn[i][[0, 5, 10, 13, 15, 17]].round(3))
