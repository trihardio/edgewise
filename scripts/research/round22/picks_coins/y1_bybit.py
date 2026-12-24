"""Coins that only Bybit lists: does anything rank them? Bybit gives no taker flow in its candles, so only funding, price and volume facts exist. Bars to 30 November 2026, dead coins included."""
from rank import *
from sim import F4, book, picks

F = np.load(H / "data/fwd.npz")
by = ~isbin
q30 = pd.DataFrame(np.nan_to_num(daily("qv"))).rolling(30, min_periods=20).median().to_numpy()
age = close.notna().cumsum().to_numpy()
U = by & (q30 >= 1e6) & (age >= 30) & close.notna().to_numpy()
yr = days.year.to_numpy()
print("Bybit-only coins a day over $1M", {y: int(U[yr == y].sum(1).mean()) for y in range(2021, 2027)}, "ever", int(U.any(0).sum()))
fu = pd.DataFrame(np.vstack([np.zeros((1, F4.shape[1])), F4[:-2]])).rolling(7, min_periods=5).mean().to_numpy()  # funding of the 7 days that ended at 04:00 of the signal day
r = close.pct_change(fill_method=None)
X = {"cheap to hold (funding)": -fu, "up 7 days": close.pct_change(7, fill_method=None).to_numpy(), "up 30 days": close.pct_change(30, fill_method=None).to_numpy(), "calm": -r.rolling(30, min_periods=20).std().to_numpy(),
     "near the 20-day high": (close / close.rolling(20).max()).to_numpy(), "volume rising": (pd.DataFrame(np.nan_to_num(daily("qv"))).rolling(7).mean() / q30).to_numpy(), "old": age.astype(float)}
for h in (7, 14):
    y = np.where(U, F[f"ret{h}"] - F[f"fund{h}"], np.nan)
    for k, v in X.items():
        ok = np.isfinite(v) & np.isfinite(y)
        a, b = pct(v, ok), pct(y, ok)
        n = ok.sum(1)
        a0, b0 = a - np.nanmean(a, 1, keepdims=True), b - np.nanmean(b, 1, keepdims=True)
        ic = np.nansum(a0 * b0, 1) / np.sqrt(np.nansum(a0 ** 2, 1) * np.nansum(b0 ** 2, 1))
        ic[n < 20] = np.nan
        m, t, nd = nw(ic, h)
        sc = pct(v, U)
        w = picks(np.where((np.isfinite(sc).sum(1) >= 30)[:, None], sc, np.nan), 5)
        s = st(book(w, h, start="2023-01-01", end="2026-11-28"))
        print(f"{h:2d} {k:26s} rank corr {100 * m:+.1f}% (t {t:+.1f}, {nd} days) | 5 a side: {s['cagr']}% a year, Sharpe {s['sharpe']}, fall {s['dd']}, {s['yr']}")
