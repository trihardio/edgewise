"""Inputs the other fetchers need: Deribit's expired-contract lists, Cboe index files, Yahoo prices. python fetch_inputs.py inst|cboe|yahoo"""
import sys, json, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).resolve().parent / "data"; (D / "cboe").mkdir(parents=True, exist_ok=True); get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research"}), timeout=300).read()
def inst():
    for c in ("BTC", "ETH", "USDC"):
        d = pd.DataFrame(json.loads(get(f"https://history.deribit.com/api/v2/public/get_instruments?currency={c}&kind=option&expired=true&include_old=true"))["result"]).drop_duplicates("instrument_name")
        d["exp"] = pd.to_datetime(d.expiration_timestamp, unit="ms", utc=True); d["cre"] = pd.to_datetime(d.creation_timestamp, unit="ms", utc=True); d["u"] = d.instrument_name.str.split("-").str[0]
        d[["instrument_name", "u", "strike", "option_type", "exp", "cre"]].to_parquet(D / ("i_USDC.parquet" if c == "USDC" else f"inst_{c}.parquet")); print(c, len(d))
def cboe():
    for s in "VIX VIX3M VIX9D VIX6M VVIX SKEW PUT BXM BXMD CNDR BFLY PPUT CLL VXTH PUTY WPUT CMBO VXN RVX GVZ OVX VXEEM VXAPL VXGOG VXAZN VXIBM VXGS VXSLV VXEWZ VXFXI VXD VXEFA VXGDX".split():
        (D / f"cboe/{s}.csv").write_bytes(get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv")); print(s, end=" ")
def yahoo():
    import yfinance as yf; o = []
    for t in "SVXY VXX VIXY UVXY SVIX VIXM SPY TLT SVOL TAIL ^IRX".split():
        d = yf.download(t, start="1990-01-01", auto_adjust=False, progress=False); d.columns = [c[0] for c in d.columns]; o.append(d.assign(t=t).reset_index())
    pd.concat(o).to_parquet(D / "yahoo.parquet")
if __name__ == "__main__": globals()[sys.argv[1]]()
