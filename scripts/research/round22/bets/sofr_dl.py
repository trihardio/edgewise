"""Hourly quotes of every KXSOFRD market since 4 November -> data/sofr_q.parquet, sofr_list.parquet"""
from kal import *
R, c = [], ""
while True:
    j = get("/markets", series_ticker="KXSOFRD", status="settled", min_close_ts=ts("2026-11-04T12:00:00"), limit=1000, cursor=c); R += [(m["ticker"], m["event_ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], m["strike_type"], fl(m.get("floor_strike")), fl(m.get("cap_strike")), fl(m["volume_fp"]), str(m["expiration_value"])) for m in j["markets"]]; c = j.get("cursor") or ""
    if not c or not j["markets"]: break
L = pd.DataFrame(R, columns="t e open close r st f cap vol x".split()); L.to_parquet(D / "sofr_list.parquet"); Q = []
for e, g in L.groupby("e"):
    for m in get("/markets/candlesticks", market_tickers=",".join(g.t), start_ts=int(g.open.min()), end_ts=int(g.close.max()), period_interval=60)["markets"]: Q += [(m["market_ticker"], z["end_period_ts"], fl(z["yes_bid"]["close_dollars"]), fl(z["yes_ask"]["close_dollars"]), fl(z["volume_fp"])) for z in m["candlesticks"]]
pd.DataFrame(Q, columns="t ts bid ask vol".split()).to_parquet(D / "sofr_q.parquet"); print("markets", len(L), "events", L.e.nunique(), "rows", len(Q))
