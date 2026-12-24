"""Every trade of a series (time, YES price, contracts, side of the taker) -> data/trades_<series>.parquet. trades.py SERIES.."""
import json, glob
from kal import *
MK = D.parents[2] / "round21/wildcard/data/mk"
for s in sys.argv[1:]:
    m = {x["t"]: x for f in glob.glob(f"{MK}/{s}_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}; R = []; T = [x for x in m.values() if float(x["v"] or 0) > 0]; print(s, len(T), flush=True)
    for i, x in enumerate(T):
        c = ""
        while True:
            j = get("/historical/trades" if x["c"] < "2026-11-04T12" else "/markets/trades", ticker=x["t"], limit=1000, cursor=c)
            R += [(x["t"], y["created_time"], fl(y["yes_price_dollars"]), fl(y["count_fp"]), y["taker_side"], bool(y.get("is_block_trade"))) for y in j["trades"]]; c = j.get("cursor") or ""
            if not c or not j["trades"]: break
        if i % 200 == 199: print(i + 1, len(R), flush=True)
    q = pd.DataFrame(R, columns="t time price n side block".split()); q["time"] = pd.to_datetime(q.time, utc=True, format="ISO8601").dt.tz_localize(None).astype("datetime64[ns]"); q.to_parquet(D / f"trades_{s}.parquet"); print("trades", len(q), "markets", q.t.nunique(), "contracts", round(q.n.sum()), flush=True)
