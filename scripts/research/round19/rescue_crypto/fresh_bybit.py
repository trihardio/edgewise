"""Fresh read B world: coins that trade as Bybit perps and never had a Binance perp bar in this panel."""
import rally as Q
from common import *
import trades_book as T
from edgewise.ta import indicators as ind
u = panel.universe(); idx = T.idx; N = T.N
u = u[(u.exchange == "bybit") & u.use_series & ~u.not_a_coin]
bn = set(panel.universe().query("exchange=='binance'").symbol)
u = u[~u.symbol.isin(bn)]
H, KEYS = {}, []
for s in u.symbol:
    try: h = panel.load(s, "1h", "bybit")
    except FileNotFoundError: continue
    if len(h) > 24 * 45: H[f"bybit:{s}"] = h
qd = pd.DataFrame({k: h["quote_volume"].groupby(h.index.floor("D")).sum() for k, h in H.items()})
med = qd.rolling(30, min_periods=15).median(); age = qd.notna().cumsum(); rank = med.rank(axis=1, ascending=False).where((med >= 2e6) & (age >= 30))
H = {k: h for k, h in H.items() if rank[k].notna().any()}; KEYS = list(H)
px = np.full((len(KEYS), N), np.nan, np.float32); cf = np.zeros((len(KEYS), N + 1), np.float32); end, BARS = [], {}
for j, (k, h) in enumerate(H.items()):
    c = h["close"].reindex(idx).to_numpy(float); last = np.flatnonzero(np.isfinite(c))[-1]
    p = h["open"].reindex(idx).ffill().to_numpy(copy=True).astype(float); p[last + 1:] = c[last]; px[j] = p; end.append(last)
    try: cf[j, 1:] = np.cumsum(funding(k).reindex(idx).fillna(0).to_numpy(float))
    except Exception as e: print("no funding", k, e)
    d = resample(h, "4h")["close"]; e = ((d.index - idx[0]).total_seconds() // 3600).astype(int).to_numpy() + 4
    BARS[k] = dict(e=e, rk=rank[k].reindex(idx[np.minimum(e, N - 1)].floor("D") - pd.Timedelta(days=1)).to_numpy(np.float32), rsi=ind.rsi(d, 14).to_numpy(np.float32),
                   dist={n: (d / ind.ema(d, n) - 1).to_numpy(np.float32) for n in (100, 200, 300)})
T.px, T.cf, T.end, T.KEYS, T.KI = px, cf, np.array(end), KEYS, {k: i for i, k in enumerate(KEYS)}
Q.BARS = BARS
if __name__ == "__main__":
    print("coins", len(KEYS), "ranked by year", rank.notna().sum(axis=1).groupby(rank.index.year).median().to_dict(), "with funding", int((cf[:, -1] != 0).sum()))
    f = lambda r, a="2021-07": {k: v if isinstance(v, str) else round(float(v), 2) for k, v in T.stat(r * .5, a).items()}
    m = Q.signals(60, 200, 40); r, ex = Q.book(m, 336, detail=True); print("FROZEN 1x", f(r), len(m), "slots", round(ex["2022":].mean(), 2)); print("2x", f(Q.book(m, 336, cost=2)))
    print("longs instead (mirror)", f(Q.book(m, 336, sd=1)))
    print("uptrend twin short", f(Q.book(Q.signals(60, 200, 40, "L"), 336)))
