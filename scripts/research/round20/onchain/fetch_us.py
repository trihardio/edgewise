"""US crypto stocks and funds, daily adjusted open and close from Yahoo -> data/us_open.parquet, us_close.parquet."""
import time, pandas as pd, yfinance as yf
from lib import D
N = "MARA RIOT CLSK HUT BITF HIVE WULF CIFR CORZ IREN BTBT CAN SOS GREE SDIG ARBK DGHI BTDR MIGI SLNH BTCS COIN MSTR GLXY CRCL HOOD BKKT WGMI BLOK BITO IBIT GBTC ETHE SPY QQQ SOXL ARKK".split()
O, C, V = {}, {}, {}
for n in N:
    for k in range(3):
        try: h = yf.Ticker(n).history(start="2015-01-01", auto_adjust=True); break
        except Exception as e: print(n, e); h = []; time.sleep(4)  # noqa: BLE001
    if len(h) < 50: print("none", n); continue
    h.index = h.index.tz_localize(None).normalize(); O[n], C[n], V[n] = h.Open, h.Close, h.Close * h.Volume; print(n, h.index[0].date(), h.index[-1].date(), len(h), flush=True); time.sleep(1)
for k, x in (("open", O), ("close", C), ("dvol", V)): pd.DataFrame(x).to_parquet(D / f"us_{k}.parquet")
