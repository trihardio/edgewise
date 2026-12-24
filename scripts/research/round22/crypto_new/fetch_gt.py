"""Open interest of every perp as it was RECORDED at the time, first half hour of each month (Tardis.dev's free first-of-month files, first 1.5 MB of each). `fetch_gt.py gate-io-futures 2020-08`."""
import sys, time, urllib.error, urllib.request, zlib
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
O = Path(__file__).resolve().parent / "data/oi_rec"; O.mkdir(parents=True, exist_ok=True); ex = sys.argv[1]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1500000
for m in pd.date_range(sys.argv[2] + "-01", "2026-12-01", freq="MS"):
    f = O / f"{ex}_{m:%Y-%m}.parquet"
    if f.exists(): continue
    b = None
    for k in range(5):
        try: b = urllib.request.urlopen(urllib.request.Request(f"https://datasets.tardis.dev/v1/{ex}/derivative_ticker/{m:%Y/%m/%d}/PERPETUALS.csv.gz", headers={"User-Agent": "paper-research-reader", "Range": f"bytes=0-{N}"}), timeout=90).read(); break
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 404, 416): break
            time.sleep(10 * (k + 1))
        except OSError: time.sleep(10 * (k + 1))
    if not b or len(b) < 100: print(ex, m.date(), "nothing", flush=True); continue
    t = zlib.decompressobj(31).decompress(b).decode("utf8", "ignore").split("\n"); h = t[0].split(","); x = pd.DataFrame([r for r in (l.split(",") for l in t[1:-1]) if len(r) == len(h)], columns=h)
    for c in ("open_interest", "mark_price", "last_price", "funding_rate"): x[c] = pd.to_numeric(x[c], errors="coerce")
    y = x[x.open_interest.notna()].groupby("symbol").agg(oi_first=("open_interest", "first"), oi=("open_interest", "last"), n=("open_interest", "size")); y["mark"] = x.groupby("symbol").mark_price.last(); y["last"] = x.groupby("symbol").last_price.last(); y["funding"] = x.groupby("symbol").funding_rate.last(); y["until"] = pd.to_datetime(int(x.timestamp.iloc[-1]), unit="us"); y.reset_index().to_parquet(f)
    if m.month in (1, 7): print(ex, m.date(), len(y), "coins of", x.symbol.nunique(), "until", y.until.iloc[0], flush=True)
    time.sleep(.6)
print(ex, "done", flush=True)
