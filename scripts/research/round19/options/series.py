"""Refresh Deribit fixings, DVOL, perp (from 2017 for BTC) and funding into data/ (round 14's caches stay untouched)."""
import sys, importlib.util
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; W = H.parent.parent / "round14/w3_options"; sys.path.insert(0, str(W))
import fetch_deribit as F
if __name__ == "__main__":
    F.END = pd.Timestamp.now("UTC").floor("h")
    for c in ("BTC", "ETH"):
        F.START = pd.Timestamp("2018-08-20" if c == "BTC" else "2019-03-14", tz="UTC")
        old = pd.read_csv(W / f"cache/funding_{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]
        o = {"delivery": F.delivery(f"{c.lower()}_usd"), "dvol": F.dvol_hourly(c), "perp": F.perp_hourly(f"{c}-PERPETUAL")}
        r, t = {}, pd.Timestamp("2019-05-01", tz="UTC")
        while t < F.END:
            u = min(t + pd.Timedelta(days=30), F.END)
            if not (t >= old.index[0] and u <= old.index[-1]):
                r |= {int(x["timestamp"]): float(x["interest_8h"]) for x in F.get_json(F.DERIBIT, "get_funding_rate_history", {"instrument_name": f"{c}-PERPETUAL", "start_timestamp": int(t.timestamp()*1000), "end_timestamp": int(u.timestamp()*1000)})}
            t = u
        n = pd.Series(r, dtype=float); n.index = pd.to_datetime(n.index, unit="ms", utc=True); o["fund8h"] = pd.concat([old, n]).groupby(level=0).last()
        for k, s in o.items(): s.rename(k).to_frame().to_parquet(H / f"data/{k}_{c}.parquet"); print(c, k, len(s), s.index[0], s.index[-1], flush=True)
