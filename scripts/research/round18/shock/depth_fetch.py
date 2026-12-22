"""BTC order book depth files (Binance Vision bookDepth) to 1-minute quote depth within 1% and 5% of price. depth_fetch.py 2023-01-01 2024-01-01"""
import io, sys, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
C = Path(__file__).resolve().parent / "cache/depth"; C.mkdir(parents=True, exist_ok=True)
S = "BTCUSDT"

def one(d):
    p = C / f"{S}-{d}.parquet"
    if p.exists(): return "have"
    try:
        with urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{S}/{S}-bookDepth-{d}.zip", timeout=60) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
    except urllib.error.HTTPError as e:
        return f"{d} {e.code}"
    except Exception as e:
        return f"{d} {type(e).__name__}"
    x = pd.read_csv(z.open(z.namelist()[0]))
    x["timestamp"] = pd.to_datetime(x["timestamp"], utc=True, format="mixed")
    x = x[x.percentage.isin([-5, -1, 1, 5])].pivot_table(index="timestamp", columns="percentage", values="notional", aggfunc="last")
    x.columns = [f"n{int(c)}".replace("-", "m") for c in x.columns]
    x.resample("1min", label="right", closed="right").last().astype("float32").to_parquet(p)   # stamp = end of the minute
    return "ok"

if __name__ == "__main__":
    days = [str(d.date()) for d in pd.date_range(sys.argv[1], sys.argv[2], inclusive="left")]
    with ThreadPoolExecutor(6) as ex: r = list(ex.map(one, days))
    print(pd.Series(r).value_counts().head(20).to_string())
