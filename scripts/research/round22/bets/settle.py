"""When was each TruEV day settled (UTC), so when was the value surely public? -> data/truev_settle.csv"""
from kal import *
R = {}
for path, extra in (("/markets", {"status": "settled"}), ("/historical/markets", {})):
    c = ""
    while True:
        j = get(path, series_ticker="KXTRUEV", limit=1000, cursor=c, **extra)
        for m in j["markets"]: R[m["event_ticker"]] = (m.get("settlement_ts"), m.get("open_time"), m.get("close_time"), m.get("expiration_value"))
        c = j.get("cursor") or ""
        if not c or not j["markets"]: break
d = pd.DataFrame([(e, *v) for e, v in R.items()], columns="e settled open close x".split()); d["d"] = pd.to_datetime(d.e.str.split("-").str[1], format="%y%b%d"); d = d.sort_values("d"); d["settled"] = pd.to_datetime(d.settled, utc=True, format="ISO8601").dt.tz_localize(None); d["h"] = (d.settled - d.d).dt.total_seconds() / 3600 - 24; d.to_csv(D / "truev_settle.csv", index=False)
wk = d[d.d.dt.dayofweek < 4]; print(len(d), "days; hour of settling on the next day, Monday to Thursday events:", wk.h.describe().round(1).to_dict(), "later than 15:00:", [(str(a.date()), round(b, 1)) for a, b in zip(wk.d, wk.h) if b > 15][:30]); fr = d[d.d.dt.dayofweek == 4]; print("Friday events", fr.h.round(1).tolist()); print("open hour", pd.to_datetime(d.open).dt.strftime("%H:%M").value_counts().head(4).to_dict(), "close", pd.to_datetime(d.close).dt.strftime("%H:%M").value_counts().head(4).to_dict())
