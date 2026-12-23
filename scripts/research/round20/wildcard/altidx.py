"""Hedge basket: the 15 most traded coins of the last 14 days apart from BTC, ETH and stables, equal weights set at 00:00 UTC, known the day before. Hourly log price and funding -> data/alt15.npz."""
from upfade import *
dq = np.load(S / "dqv.npy", mmap_mode="r"); nd = dq.shape[1]; med = pd.DataFrame(np.asarray(dq, np.float32).T).rolling(14, min_periods=10).median().shift(1).to_numpy().copy(); bad = [base[k] for k in ("BTC", "ETH", "USDC", "PAXG", "XAUT", "BTCDOM", "DEFI") if k in base]; med[:, bad] = np.nan
R_ = np.zeros(NH); F_ = np.zeros(NH); pk = None; use = {}
for d in range(20, NH // 24):
    if d < nd: m = med[d]; pk = np.argsort(-np.nan_to_num(m))[:15]      # December 2026 keeps the last November basket
    for i in pk: use.setdefault(int(i), []).append(d)
for i, ds in use.items():
    o, f, _ = arr(i)
    for d in ds:
        a = d * 24; x = o[a:a + 25]
        if len(x) < 25: x = np.r_[x, np.full(25 - len(x), np.nan)]
        if not np.isfinite(x[0]): continue
        x = pd.Series(x).ffill().values; R_[a:a + 24] += np.diff(x) / x[0] / 15; F_[a:a + 24] += np.nan_to_num(f[a:a + 24]) / 15
np.savez(D / "alt15.npz", R=R_, F=F_); print("alt basket by year %", {int(y): round(100 * R_[np.repeat(YR, 24)[:NH] == y].sum(), 0) for y in np.unique(YR)}, "coins used", len(use))
