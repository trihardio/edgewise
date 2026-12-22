"""1-minute bars after every crypto paper plan (3 days intraday, 10 days swing), one parquet a symbol.
Binance perps: daily zips from data.binance.vision (no API weight, so the live app keeps its limit). Bybit and Binance spot: REST."""
import io, time, zipfile, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).parent
a = pd.concat([pd.read_csv(H / f"data/{k}.csv").assign(src=k) for k in ("trades", "unfilled", "positions")])
a = a[a.mkt == "crypto"].copy(); a["t0"] = a.created.fillna(a.opened)
a["t1"] = a.t0 + a.kind.eq("intraday").map({True: 3, False: 10}) * 86400
C = ["t", "o", "h", "l", "c", "v"]

def day(s, d):
    u = f"https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{d}.zip"
    for k in range(4):
        try: r = requests.get(u, timeout=30)
        except requests.RequestException: time.sleep(3); continue
        if r.status_code == 404: return None
        if r.ok:
            x = pd.read_csv(zipfile.ZipFile(io.BytesIO(r.content)).open(f"{s}-1m-{d}.csv"), header=None, low_memory=False).iloc[:, :6]
            x.columns = C; x = x[pd.to_numeric(x.t, errors="coerce").notna()].astype(float); x["t"] //= 1000
            return x
        time.sleep(3)

def one(it):
    sym, g = it; f = H / f"data/m1/{sym.replace(':', '-')}.parquet"
    if f.exists(): return
    v, s = sym.split(":"); perp = s.endswith(".P"); s = s.removesuffix(".P"); out = []
    if v == "BINANCE" and perp:
        ds = sorted({d.strftime("%Y-%m-%d") for x, y in zip(g.t0, g.t1) for d in pd.date_range(pd.Timestamp(x, unit="s").floor("D"), pd.Timestamp(min(y, 1797897600 - 1), unit="s"), freq="D")})
        out = [x for d in ds if (x := day(s, d)) is not None]
    else:
        x, y = g.t0.min() // 60 * 60, min(g.t1.max(), time.time() - 60)
        while x < y:
            if v == "BYBIT":
                r = requests.get("https://api.bybit.com/v5/market/kline", params=dict(category="linear" if perp else "spot", symbol=s, interval="1", start=int(x * 1000), end=int(min(y, x + 999 * 60) * 1000), limit=1000), timeout=30).json()["result"].get("list", [])[::-1]
            else: r = requests.get("https://data-api.binance.vision/api/v3/klines", params=dict(symbol=s, interval="1m", startTime=int(x * 1000), endTime=int(y * 1000), limit=1000), timeout=30).json()
            if not r or not isinstance(r, list): break
            k = pd.DataFrame([[int(b[0]) // 1000, *map(float, b[1:6])] for b in r], columns=C); out.append(k); x = k.t.iloc[-1] + 60; time.sleep(.1)
    if out: pd.concat(out).drop_duplicates("t").sort_values("t").astype(float).to_parquet(f)
    else: print("no data", sym, flush=True)
with ThreadPoolExecutor(8) as p: list(p.map(one, a.groupby("sym")))
print("done", len(list((H / "data/m1").glob("*.parquet"))))
