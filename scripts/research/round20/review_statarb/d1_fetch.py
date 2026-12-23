"""15m bars and funding for 1-22 December 2026 from Binance's public futures API, for every eligible coin at 30 November."""
import time, json, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'
from pathlib import Path
OUT = Path(__file__).parent / "data"; (OUT / "dec15").mkdir(exist_ok=True)
u = pd.read_parquet(OUT / "days.parquet"); c = pd.read_csv(OUT.parents[1] / "statarb/data/coins.csv"); meme = set(c[c.cls == "meme"].symbol)
u = u[(u.day == u.day.max()) & (u.ex == "binance") & (u.med >= 1.5e6) & ~u.sym.isin(meme)]
def get(p):
    for i in range(4):
        try:
            r = S.get("https://fapi.binance.com" + p, timeout=60); r.raise_for_status(); return r.json()
        except Exception as e:
            err = e; time.sleep(3 * (i + 1))
    print("fail", p, err); return []
a = int(pd.Timestamp("2026-12-01", tz="UTC").timestamp() * 1000); b = int(pd.Timestamp("2026-12-23", tz="UTC").timestamp() * 1000)
print(len(u), "coins")
def one(s):
    f = OUT / "dec15" / f"{s}.parquet"
    if f.exists(): return
    k = get(f"/fapi/v1/klines?symbol={s}&interval=15m&startTime={a}&endTime={b-1}&limit=1500")
    if k and len(k) == 1500: k += get(f"/fapi/v1/klines?symbol={s}&interval=15m&startTime={k[-1][0]+1}&endTime={b-1}&limit=1500")
    time.sleep(.3)
    if not k: return
    d = pd.DataFrame([[x[0], *map(float, x[1:6]), float(x[7])] for x in k], columns="t open high low close volume quote_volume".split()); d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
    fu = get(f"/fapi/v1/fundingRate?symbol={s}&startTime={a}&endTime={b-1}&limit=1000"); time.sleep(.3)
    fr = pd.Series({pd.Timestamp(x["fundingTime"], unit="ms", tz="UTC").round("min"): float(x["fundingRate"]) for x in fu}, dtype=float); d["fund"] = fr.reindex(d.index).fillna(0) if len(fr) else 0.0
    d.to_parquet(f)
with ThreadPoolExecutor(3) as ex: list(ex.map(one, u.sym))
print("done", len(list((OUT / "dec15").glob("*.parquet"))))
