"""Yahoo daily bars (raw OHLC + adjusted close) of every ticker that was ever in the S&P 500/400/600 snapshots or the Nasdaq-100 since 2016 -> data/px/<batch>.parquet. Resumable."""
import json, sys, time, warnings; warnings.filterwarnings("ignore")
import logging; logging.disable(logging.CRITICAL)
from pathlib import Path
import pandas as pd, yfinance as yf
D = Path(__file__).parent / "data"; (D / "px").mkdir(exist_ok=True); R = Path(__file__).resolve().parents[1].parent / "ndx_history"
s = json.loads((D / "snaps.json").read_text()); ever = set()
for v in s.values():
    for x in v.values(): ever |= set(x)
for v in json.loads((R / "snapshots.json").read_text()).values(): ever |= set(v)
for c in json.loads((R / "changes.json").read_text()): ever |= {a["ticker"] for a in c["added"] + c["removed"]}
for t in json.loads((R / "ticker_changes.json").read_text()): ever |= {t["new"], t["old"]}
ever |= {"SPY", "QQQ", "MDY", "IJR", "IWM", "RSP", "^VIX", "^IRX", "TLT", "GLD", "BIL"}
ever = sorted(t.replace(".", "-") for t in ever); print(len(ever), "tickers")
for i in range(0, len(ever), 60):
    f = D / "px" / f"{i:05d}.parquet"
    if f.exists(): continue
    d = yf.download(ever[i:i + 60], start="2003-01-01", auto_adjust=False, progress=False, threads=4, group_by="ticker")
    r = []
    for t in dict.fromkeys(d.columns.get_level_values(0)):
        x = d[t].dropna(subset=["Close"])
        if len(x) > 30: r.append(pd.DataFrame({"sym": t, "day": x.index.tz_localize(None) if x.index.tz else x.index, "o": x["Open"], "h": x["High"], "l": x["Low"], "c": x["Close"], "ac": x["Adj Close"], "v": x["Volume"]}).astype({k: "float32" for k in ("o", "h", "l", "c", "ac", "v")}))
    if r: pd.concat(r).to_parquet(f, index=False)
    print(i, len(r), "of", len(ever[i:i + 60]), flush=True); time.sleep(1)
