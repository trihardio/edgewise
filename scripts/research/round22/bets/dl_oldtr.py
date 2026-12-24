"""Every trade of the TruEV markets before August -> data/truev_old_trades.parquet"""
from kal import *
L = pd.read_parquet(D / "truev_old_list.parquet"); R = []
for i, t in enumerate(L.t[L.vol > 0]):
    c = ""
    while True:
        j = get("/historical/trades", ticker=t, limit=1000, cursor=c); R += [(t, y["created_time"], fl(y["yes_price_dollars"]), fl(y["count_fp"]), y["taker_side"]) for y in j["trades"]]; c = j.get("cursor") or ""
        if not c or not j["trades"]: break
q = pd.DataFrame(R, columns="t time price n side".split()); q["time"] = pd.to_datetime(q.time, utc=True, format="ISO8601").dt.tz_localize(None).astype("datetime64[ns]"); q.to_parquet(D / "truev_old_trades.parquet"); print("done", len(q), q.t.nunique(), round(q.n.sum()))
