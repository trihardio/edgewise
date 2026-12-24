"""One-minute quotes of every TruEV market that closed since 2 November -> data/truev_min.parquet"""
from kal import *
L = listing("KXTRUEV"); L.to_parquet(D / "list_KXTRUEV.parquet"); print(len(L), time.strftime("%m-%d", time.gmtime(L.close.min())), time.strftime("%m-%d", time.gmtime(L.close.max())), flush=True); R = []
for e, b in L.groupby("event"):
    T = b.t.tolist(); a, z = int(b.open.min()), int(b.close.max()); n = max(1, 9900 // (3 * 60 + 16))
    for h in range(a, z, 3 * 3600):
        for i in range(0, len(T), n):
            for m in get("/markets/candlesticks", market_tickers=",".join(T[i:i + n]), start_ts=h, end_ts=min(h + 3 * 3600, z), period_interval=1)["markets"]:
                R += [(m["market_ticker"], c["end_period_ts"], fl(c["yes_bid"]["close_dollars"]), fl(c["yes_ask"]["close_dollars"]), fl(c["volume_fp"])) for c in m["candlesticks"]]
    print(e, len(R), flush=True)
q = pd.DataFrame(R, columns="t ts bid ask vol".split()).drop_duplicates(["t", "ts"]); q.to_parquet(D / "truev_min.parquet"); print("done", len(q), q.t.nunique())
