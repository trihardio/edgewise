"""Country and commodity ETF daily bars (Yahoo chart answer, dividends folded in) -> data/etf_o.parquet, etf_c.parquet (adjusted), etf_v.parquet"""
import sys; sys.dont_write_bytecode = True
import json, time
from pathlib import Path
import numpy as np, pandas as pd
import net
ME = Path(__file__).parent; D = ME / "data/etf"; D.mkdir(exist_ok=True)
S = "SPY QQQ IWM TLT IEF SHY BIL EWZ EWJ EWG EWU EWC EWA EWW EWH EWT EWY EWS EWM THD EIDO EPHE INDA TUR EZA EPOL EWI EWP EWQ EWN EWL EWD EWK EWO EIS ARGT ECH EPU GXG GREK MCHI FXI VNM KSA QAT UAE NORW EDEN EFNL ENZL NGE PAK EGPT GLD SLV USO BNO UNG URA CORN WEAT SOYB CANE LIT PPLT PALL CPER DBA DBB COPX GDX XLE XOP KWEB ITA JETS XBI ICLN TAN".split()
O, C, V = {}, {}, {}
for s in S:
    try:
        p = D / f"{s}.json"
        if not p.exists(): p.write_bytes(net.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1356998400&period2=1798000000&interval=1d&events=div"))
        j = json.loads(p.read_bytes())["chart"]["result"][0]
    except Exception as e: print(s, repr(e)[:80], flush=True); continue  # noqa: BLE001,E701
    q = j["indicators"]["quote"][0]; d = pd.to_datetime(j["timestamp"], unit="s").normalize(); a = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], d); c = pd.Series(q["close"], d); f = a / c
    O[s], C[s], V[s] = pd.Series(q["open"], d) * f, a, pd.Series(q["volume"], d) * c; time.sleep(.5)
o, c, v = (pd.DataFrame({k: x[~x.index.duplicated()] for k, x in z.items()}).sort_index().astype("f4") for z in (O, C, V)); [x.to_parquet(ME / f"data/etf_{n}.parquet") for n, x in (("o", o), ("c", c), ("v", v))]
print(c.shape, c.index[-1], {s: (c[s].first_valid_index().year, c[s].last_valid_index().date().isoformat()) for s in c if c[s].last_valid_index() < c.index[-3]}); r = c.pct_change(fill_method=None); print("flat share", (r == 0).mean().sort_values().tail(4).round(3).to_dict(), "biggest", r.abs().max().sort_values().tail(6).round(2).to_dict())
