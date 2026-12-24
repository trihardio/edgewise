"""Hourly quotes of the "daily change of the petrol price in state X" markets (new since 11 November 2026), incl. 24 December -> data/wide/q_state.parquet, list_state.parquet"""
from kal import *
P = D / "wide"; L = pd.read_parquet(P / "list.parquet"); L = L[L.s.str.startswith("KXAAAGASCD")].drop_duplicates("t"); S = sorted(L.s.unique()); X = []
for s in S:  # 24 December closed after the list was made
    for m in get("/markets", series_ticker=s, status="settled", min_close_ts=ts("2026-12-23T12:00:00"), limit=200)["markets"]: X.append((s, m["ticker"], m["event_ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], fl(m.get("volume_fp")), str(m.get("expiration_value"))))
L = pd.concat([L[["s", "t", "e", "open", "close", "r", "vol", "x"]], pd.DataFrame(X, columns="s t e open close r vol x".split())]).drop_duplicates("t"); L["x"] = L.x.astype(str); L.to_parquet(P / "list_state.parquet"); print("markets", len(L), "events", L.e.nunique(), flush=True); R = []
L["b"] = L.close // 86400
for b, g in L[L.vol > 0].groupby("b"):
    for i in range(0, len(g), 100):
        h = g[i:i + 100]
        for m in get("/markets/candlesticks", market_tickers=",".join(h.t), start_ts=int(h.open.min()), end_ts=int(h.close.max()) + 3600, period_interval=60)["markets"]:
            R += [(m["market_ticker"], c["end_period_ts"], fl(c["yes_bid"]["close_dollars"]), fl(c["yes_ask"]["close_dollars"]), fl(c["price"].get("mean_dollars")), fl(c["volume_fp"])) for c in m["candlesticks"]]
    print(time.strftime("%m-%d", time.gmtime(b * 86400)), len(g), len(R), flush=True)
q = pd.DataFrame(R, columns="t ts bid ask mean vol".split()); q.to_parquet(P / "q_state.parquet"); print("done", len(q), q.t.nunique(), flush=True)
