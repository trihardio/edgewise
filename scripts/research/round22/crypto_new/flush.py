"""When the whole market is flushed: does the sum of forced longs (or shorts) over all coins time the coin market? Gate daily, October 2023 to December 2026. Basket = equal weight of the top 100, 5 bps + slippage a side."""
from g2 import *
from f1 import rep
B = np.where(U, 1., 0.); B /= np.maximum(B.sum(1, keepdims=True), 1); r = (B * P.net).sum(1); cost = (B * P.side).sum(1); m = P.idx >= pd.Timestamp("2023-11-01"); ix = P.idx[m]; rows = []; coins = [c for c in L.columns if c in set(P.coin)]
Lt, St, Ot = (q[coins].sum(axis=1) for q in (L, S, O)); print("basket itself", end=" "); rep(pd.Series(r[m], ix), "always long")
for nm, x in (("long_liq", Lt / Ot), ("short_liq", St / Ot), ("net_long_liq", (Lt - St) / Ot), ("share_long", Lt / (Lt + St))):
    for n in (1, 3, 7):
        f = x.rolling(n).mean(); q = f.rolling(120, min_periods=40).rank(pct=True); q.index = q.index + pd.Timedelta(days=1); q = q.reindex(P.idx).to_numpy()
        for th in (.9, .1):
            hit = q > th if th > .5 else q < th
            for H in (1, 3, 7):
                on = pd.Series(hit).rolling(H, min_periods=1).max().fillna(0).to_numpy(); y = on * r - np.abs(np.diff(on, prepend=0)) * cost; s = st(y[m]); ev = int((np.diff(hit[m].astype(int), prepend=0) > 0).sum()); e = [r[t:t + H].sum() for t in np.flatnonzero(hit & m) if t + H < len(r)]
                rows.append((nm, n, "high" if th > .5 else "low", H, ev, round(100 * np.mean(e), 2), round(100 * on[m].mean()), round(s["cagr"], 1), round(s["sh"], 2), {int(k): round(st(g)["sh"], 1) for k, g in pd.Series(y[m], ix).groupby(ix.year)}))
T = pd.DataFrame(rows, columns="signal days side hold events mean_pct in_market cagr sharpe by_year".split()); log([["market_flush", f"{a.signal}|{a.days}|{a.side}|{a.hold}", a.cagr, a.sharpe, "", "", ""] for a in T.itertuples()]); print(T.sort_values("sharpe").iloc[list(range(6)) + list(range(-10, 0))].to_string()); print("versions", len(T), "positive", (T.sharpe > 0).mean().round(2), "median", T.sharpe.median())
