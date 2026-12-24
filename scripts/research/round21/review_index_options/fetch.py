"""Own downloads: every VX monthly settlement file from Cboe, VIX and COR from Cboe, prices from Yahoo."""
import datetime as dt, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
D = Path(__file__).parent / "data"; V = D / "vx"
C = "FGHJKMNQUVXZ"
def third_friday(y, m):
    d = dt.date(y, m, 1); return d + dt.timedelta((4 - d.weekday()) % 7 + 14)
def exp(y, m):
    y2, m2 = (y, m + 1) if m < 12 else (y + 1, 1)
    return third_friday(y2, m2) - dt.timedelta(30)
def get(ym):
    y, m = ym; e = exp(y, m); f = V / f"{y}-{m:02d}.csv"
    if f.exists(): return
    urls = [f"https://cdn.cboe.com/resources/futures/archive/volume-and-price/CFE_{C[m-1]}{y%100:02d}_VX.csv"] if y < 2014 else []
    if y >= 2013:
        urls += [f"https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{e+dt.timedelta(k)}.csv" for k in (0, -1, 1, -2)]
    for u in urls:
        r = requests.get(u, timeout=40)
        if r.ok and "Trade Date" in r.text[:600]:
            t = r.text; f.write_text(t[t.index("Trade Date"):]); return
    print("missing", ym, e)
if __name__ == "__main__":
    with ThreadPoolExecutor(8) as p:
        list(p.map(get, [(y, m) for y in range(2004, 2028) for m in range(1, 13) if (y, m) <= (2027, 8)]))
    for s in ("VIX", "COR1M", "COR3M"):
        r = requests.get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv", timeout=40); r.raise_for_status()
        (D / f"{s}.csv").write_text(r.text)
    import yfinance as yf
    T = "XLK XLF XLE XLV XLI XLP XLU XLB XLY SVXY SPY VIXY ^SP500TR ^IRX".split()
    x = yf.download(T, start="1998-12-01", auto_adjust=False, actions=True, progress=False)
    x[["Close", "Adj Close", "Volume"]].stack(future_stack=True).reset_index().to_parquet(D / "px.parquet")
    print(x["Close"].notna().sum(), x["Close"].index[-1])
