"""The lab's tape stops at the 18 Dec expiry. Fetch the still-listed Friday expiries so the November and December entries can be marked."""
import json, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
O = Path(__file__).resolve().parent / "data/tape_open"; O.mkdir(exist_ok=True); B = "https://www.deribit.com/api/v2/public/"
def get(m, **k):
    for i in range(6):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(B + m + "?" + urllib.parse.urlencode(k), headers={"User-Agent": "research"}), timeout=40).read())["result"]
        except Exception as e: time.sleep(2 * (i + 1)); err = e
    raise err
a = pd.Timestamp("2026-11-05", tz="UTC"); now = pd.Timestamp.now("UTC"); ms = lambda t: int(t.timestamp() * 1000)
def bars(x):
    time.sleep(.5); r = get("get_tradingview_chart_data", instrument_name=x["instrument_name"], start_timestamp=max(ms(a), x["creation_timestamp"]), end_timestamp=ms(now), resolution="60"); r.pop("status", None)
    d = pd.DataFrame(r); return d[d.volume > 0].assign(name=x["instrument_name"]) if len(d) else None
for c, lo, hi in (("BTC", 25e3, 100e3), ("ETH", 700, 4000)):
    I = pd.DataFrame(get("get_instruments", currency=c, kind="option", expired="false")); e = pd.to_datetime(I.expiration_timestamp, unit="ms", utc=True); I["e"] = e
    I = I[(e.dt.day_of_week == 4) & (e < "2027-02-01") & I.strike.between(lo, hi)]
    I[["instrument_name", "strike", "option_type", "e", "creation_timestamp"]].to_parquet(O.parent / f"inst_open_{c}.parquet")
    for ex, g in I.groupby("e"):
        with ThreadPoolExecutor(4) as p: out = [z for z in p.map(bars, g.to_dict("records")) if z is not None]
        d = pd.concat(out); d.to_parquet(O / f"{c}_{ex.date()}.parquet"); print(c, ex.date(), len(g), len(d), flush=True)
