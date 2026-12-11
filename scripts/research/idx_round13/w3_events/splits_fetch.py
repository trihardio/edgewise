"""Yahoo split history for every panel stock (yfinance Ticker.splits, public, no key), one request every 0.6 s,
for the raw-price tick sensitivity (ticks on split-adjusted prices overstate the slippage of stocks that split later).
Writes data/results/research/idx_round13/w3_events/splits.json {sym: [[YYYY-MM-DD, ratio], ...]}; resumable."""
import json, pickle, sys, time
from pathlib import Path
import yfinance as yf
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data/results/research/idx_round13/w3_events/splits.json"
syms = sorted(pickle.load(open(ROOT / "data/results/research/idx_round12/panel.pkl", "rb")))
have = json.load(open(OUT)) if OUT.exists() else {}
err = []
for i, s in enumerate(syms):
    if s in have:
        continue
    time.sleep(0.6)
    try:
        sp = yf.Ticker(s.split(":")[1] + ".JK").splits
        have[s] = [[str(ix.date()), float(v)] for ix, v in sp.items()]
    except Exception as e:  # noqa: BLE001
        err.append((s, repr(e)[:60]))
    if i % 50 == 0:
        json.dump(have, open(OUT, "w"))
json.dump(have, open(OUT, "w"))
print("symbols", len(have), "with splits", sum(1 for v in have.values() if v), "errors", len(err), err[:5])
