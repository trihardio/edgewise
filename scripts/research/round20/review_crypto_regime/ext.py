"""Independent rebuild, step 2: raw Deribit hourly option bars around 12:00 UTC of every day 4-10 days before a Friday expiry. h = hours from that day's 00:00."""
from pathlib import Path
import pandas as pd, numpy as np
H = Path(__file__).resolve().parent; R19 = H.parents[1] / "round19"; D = R19 / "options/data"
for coin in ("BTC", "ETH"):
    W = []
    for f in sorted((D / "tape").glob(f"{coin}_*.parquet")) + sorted((R19 / "review_options/data/tape_open").glob(f"{coin}_*.parquet")):
        exp = pd.Timestamp(f.stem[4:], tz="UTC")
        if exp < pd.Timestamp("2019-06-28", tz="UTC") or exp > pd.Timestamp("2027-01-02", tz="UTC"): continue
        d = pd.read_parquet(f, columns=["ticks", "high", "low", "close", "volume", "name"]); d["t"] = pd.to_datetime(d.ticks, unit="ms", utc=True).astype("datetime64[ns, UTC]")
        day = d.t.dt.normalize(); n = (exp - day).dt.days; k = (n >= 4) & (n <= 10); d = d[k]; q = d.name.str.split("-", expand=True)
        W.append(pd.DataFrame(dict(exp=exp, day=day[k], n=n[k].astype("int8"), h=d.t.dt.hour.astype("int8"), K=q[2].str.replace("d", ".").astype(float), cp=np.where(q[3] == "C", 1, -1).astype("int8"), high=d.high, low=d.low, close=d.close, vol=d.volume)))
    w = pd.concat(W, ignore_index=True); w.to_parquet(H / f"data/bars_{coin}.parquet")
    a = w[(w.h >= 12) & (w.h < 16)].groupby(["exp", "day"]).size(); print(coin, len(w), "expiries", w.exp.nunique(), "median bars 12-16h by year", a.groupby(a.index.get_level_values(1).year).median().to_dict())
