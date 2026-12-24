"""Deribit USDC options (SOL, XRP, AVAX, TRX, BNB, HYPE ... and the linear BTC and ETH ones): every public trade, a file a month. Free, no key."""
import json, sys, time, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
O = Path(__file__).resolve().parent / "data/opt"; O.mkdir(parents=True, exist_ok=True); n = 0
for m in pd.date_range("2024-01-01", "2026-12-01", freq="MS"):
    f = O / f"{m:%Y-%m}.parquet"
    if f.exists(): continue
    t, end, out = int(m.timestamp() * 1000), int((m + pd.offsets.MonthBegin(1)).timestamp() * 1000) - 1, []
    while True:
        for k in range(6):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=USDC&kind=option&start_timestamp={t}&end_timestamp={end}&count=1000&sorting=asc", headers={"User-Agent": "paper-research-reader"}), timeout=40))["result"]; break
            except OSError as e: print("retry", e, flush=True); time.sleep(10 * (k + 1))
        else: raise SystemExit("gave up")
        q = r["trades"]; out += [(a["trade_id"], a["timestamp"], a["instrument_name"], a["direction"], a["price"], a["mark_price"], a["index_price"], a["iv"], a["amount"]) for a in q]; n += 1
        if not r["has_more"] or not q: break
        t = q[-1]["timestamp"] + (1 if q[0]["timestamp"] == q[-1]["timestamp"] else 0); time.sleep(.2)
    x = pd.DataFrame(out, columns="id t ins side px mark index iv amt".split()).drop_duplicates("id"); x.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f); print(f.stem, len(x), "requests", n, flush=True)
print("done", flush=True)
