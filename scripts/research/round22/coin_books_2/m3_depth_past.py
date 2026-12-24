"""Was the book of a memecoin perp ever so thin that 1% a side is right? Binance's own depth archive (bookDepth: dollars resting within 1% of the price, every 30 seconds or so), quiet days and crash days."""
import io, time, urllib.error, urllib.request, zipfile
from sim import *
MC = ["1000PEPEUSDT", "DOGEUSDT", "1000BONKUSDT", "WIFUSDT", "1000FLOKIUSDT", "POPCATUSDT", "GOATUSDT", "BRETTUSDT", "MOODENGUSDT", "FARTCOINUSDT"]; DAY = ["2023-06-15", "2024-03-05", "2024-08-05", "2025-02-03", "2025-10-10", "2025-10-11", "2026-06-15", "2026-11-16"]; out = []
for c in MC:
    for q in DAY:
        try: b = urllib.request.urlopen(urllib.request.Request(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{c}/{c}-bookDepth-{q}.zip", headers={"User-Agent": "paper-research-reader"}), timeout=30).read()
        except urllib.error.HTTPError: continue
        finally: time.sleep(.7)
        x = pd.read_csv(zipfile.ZipFile(io.BytesIO(b)).open(f"{c}-bookDepth-{q}.csv")); n = x[x.percentage.abs() == 1].pivot_table(index="timestamp", columns="percentage", values="notional").min(axis=1); out.append(dict(coin=c, day=q, rows=len(n), median=n.median(), worst1pct=n.quantile(.01), least=n.min()))
X = pd.DataFrame(out); X.to_parquet(ME / "data/depth_past.parquet"); print("dollars resting within 1% of the price, thinner side, thousands"); print((X.pivot(index="coin", columns="day", values="median") / 1e3).round(0).to_string()); print("the thinnest 1% of the day"); print((X.pivot(index="coin", columns="day", values="worst1pct") / 1e3).round(0).to_string())
