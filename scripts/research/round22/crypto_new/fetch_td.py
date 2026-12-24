"""Forced liquidations with their true side on the first day of each month (Tardis.dev's free sample, no key): Binance, Bybit, OKX, HTX, Bitget."""
import sys, time, urllib.error, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
O = Path(__file__).resolve().parent / "data/td"; O.mkdir(parents=True, exist_ok=True)
for ex in ("binance-futures", "bybit", "okex-swap", "huobi-dm-linear-swap", "bitget-futures"):
    miss = 0
    for m in pd.date_range("2020-01-01", "2026-12-01", freq="MS"):
        f = O / f"{ex}_{m:%Y-%m}.csv.gz"; no = f.with_suffix(".none")
        if f.exists() or no.exists(): continue
        for k in range(4):
            try:
                b = urllib.request.urlopen(urllib.request.Request(f"https://datasets.tardis.dev/v1/{ex}/liquidations/{m:%Y/%m/%d}/PERPETUALS.csv.gz", headers={"User-Agent": "paper-research-reader"}), timeout=90).read(); f.with_suffix(".tmp").write_bytes(b); f.with_suffix(".tmp").rename(f); break
            except urllib.error.HTTPError as e:
                if e.code in (400, 401, 404): no.touch(); miss += 1; break
                time.sleep(10 * (k + 1))
            except OSError: time.sleep(10 * (k + 1))
        time.sleep(.5)
    print(ex, len(list(O.glob(f"{ex}_*.gz"))), "files, no file", miss, flush=True)
