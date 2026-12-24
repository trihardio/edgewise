"""Hourly high and low markets ("will Bitcoin trade above X before the hour ends"): lists and one-minute quotes of those that traded. touch_dl.py SERIES.."""
import sys
from kal import *
for s in sys.argv[1:]:
    f = D / f"list_{s}.parquet"
    if not f.exists(): listing(s).to_parquet(f)
    L = pd.read_parquet(f).drop_duplicates("t"); g = L[L.vol > 0].sort_values(["event", "strike"]); print(s, "markets", len(L), "traded", len(g), "events", g.event.nunique(), time.strftime("%Y-%m-%d", time.gmtime(L.open.min())), time.strftime("%Y-%m-%d", time.gmtime(L.open.max())), "contracts", round(g.vol.sum()), flush=True)
    g["h"] = (g.close - 1) // 3600 * 3600; g = g.sort_values("h"); R = []; i = 0; hs = sorted(g.h.unique()); by = {h: list(x.t) for h, x in g.groupby("h")}
    while i < len(hs):
        T, a = [], hs[i]
        while i < len(hs) and len(T) + len(by[hs[i]]) <= 95 and (len(T) + len(by[hs[i]])) * ((hs[i] - a) // 60 + 62) < 9500 or not T: T += by[hs[i]][:95]; z = hs[i] + 3600; i += 1
        for m in get("/markets/candlesticks", market_tickers=",".join(T), start_ts=int(a), end_ts=int(z), period_interval=1)["markets"]:
            for c in m["candlesticks"]:
                p = c["price"]; R.append((m["market_ticker"], c["end_period_ts"], fl(c["yes_bid"]["close_dollars"]), fl(c["yes_ask"]["close_dollars"]), fl(p.get("low_dollars")), fl(p.get("high_dollars")), fl(c["volume_fp"])))
    q = pd.DataFrame(R, columns="t ts bid ask lo hi vol".split()); q.to_parquet(D / f"touch_{s}.parquet"); print("rows", len(q), q.t.nunique(), flush=True)
