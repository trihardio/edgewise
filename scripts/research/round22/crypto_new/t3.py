"""One-day formation compared across sources on the same months: Gate on day 1 of the month, Gate on every other day, Binance on day 1. Then a pooled first-of-month test."""
from base import *
P = Pan("2020-01-01"); U = P.uni(100); g = pd.read_parquet(D / "gate_liq.parquet", columns=["t", "coin", "long_liq_usd", "short_liq_usd"]); g["net"] = g.long_liq_usd.astype(float) - g.short_liq_usd.astype(float)
G = g.pivot_table(index="t", columns="coin", values="net", aggfunc="last"); x = pd.read_parquet(D / "td.parquet"); x["net"] = x.l - x.s
T = {e: x[x.ex == e].pivot_table(index="day", columns="c", values="net", aggfunc="sum") for e in ("binance-futures", "bybit", "okex-swap")}
def form(M, H, late=1, q=.2):
    out = {}; M = M.reindex(columns=P.coin).to_numpy(float), M.index
    for row, day in zip(*M):
        t = P.idx.searchsorted(day) + late
        if t + H > len(P.idx) or P.idx[t - late] != day: continue
        u = U[t] & ~np.isnan(P.o[t])
        if u.sum() < 30: continue
        v = np.where(u, np.nan_to_num(row) / P.med1[t], np.nan); r = pd.Series(-v).rank(pct=True, method="average").to_numpy(); L_, S_ = r > 1 - q, r <= q
        if not L_.any() or not S_.any(): continue
        fw = np.nanprod(1 + np.nan_to_num(P.ret[t:t + H]), 0) - 1 - np.nansum(P.fp[t:t + H], 0); out[day] = (np.mean(fw[L_] - 2 * P.side[L_]) - np.mean(fw[S_] + 2 * P.side[S_])) / 2
    return pd.Series(out)
f = lambda y: f"{100*y.mean():5.2f}% t {y.mean()/y.std()*len(y)**.5:5.2f} n {len(y)} up {100*(y>0).mean():.0f}%"
for H in (7, 14, 27):
    print(H, "days"); a = form(G, H); by = a.groupby(a.index.day).mean() * 100
    print("  Gate day 1   ", f(a[a.index.day == 1])); print("  Gate all days mean", f"{100*a.mean():.2f}%", "spread of the 28 day-of-month means", by[by.index <= 28].describe()[["min", "25%", "50%", "75%", "max"]].round(2).tolist())
    for e, M in T.items():
        y = form(M, H); print(f"  {e:16s}", f(y), "| since 2023-11", f(y["2023-11":]), "| before", f(y[:"2023-10"])); 
        print("       by year", (y.groupby(y.index.year).mean() * 100).round(2).to_dict())
    n = pd.DataFrame({e: form(M, H) for e, M in T.items()}); print("  mean of the three", f(n.mean(axis=1)))
