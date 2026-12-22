"""December 2026 download list: every Binance+Bybit coin still in the listing window or an open listing trade in December (first bar from 2026-09-10)."""
import json,time,urllib.request
from base import *
O=HERE/"data/dec"; n=pd.read_csv(O/"new.csv"); by={x["symbol"]:x for x in json.load(open(O/"bybit_inst.json"))}
n=n[[r.ex=="binance" or by[r.sym].get("symbolType") in ("","innovation") for r in n.itertuples()]]; bs=set(n[n.ex=="binance"].sym)
n["t"]=pd.to_datetime(n.t0,unit="ms"); n=n.sort_values("t"); print(len(n),n[["ex","sym","t"]].to_string(index=False)[:3500])
