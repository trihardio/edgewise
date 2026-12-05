"""Replay check: rebuild the bot's real placed limit plans from the candles closed at that time with limits.for_coin and
compare the limit, stop and target prices. Real orders: data/portfolio/paper.json (trades, unfilled, orders, positions)
whose setup strategy starts "Level limits". Candles: the venue's own perp klines via load_ohlcv, as the live scan reads them."""
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import pandas as pd
from common import EXTRA, FLAGS, LIVE_BARS, OUT, ROOT, TF_S  # noqa: F401

from edgewise.data.market import load_ohlcv
from edgewise.screener import limits

s = json.loads((ROOT / "data" / "portfolio" / "paper.json").read_text())
recs = [(k, x) for k in ("trades", "unfilled", "orders", "positions") for x in s[k]
        if (x.get("setup") or {}).get("strategy", "").startswith("Level limits")]
print(len(recs), "real limit plans:", dict(Counter(k for k, _ in recs)))
cache, rows = {}, []
for kind_of, x in recs:
    st = x["setup"]
    kind, tf, sym, side = st["kind"], st["tf"], x["symbol"], x["side"]
    bar_open = st["expires"] - (1 + limits.VALID_BARS) * TF_S[tf]  # open time of the last closed bar the plan was read on
    key = (sym, tf)
    if key not in cache:
        t0 = min(r[1]["setup"]["expires"] for r in recs if r[1]["symbol"] == sym and r[1]["setup"]["tf"] == tf)
        start = pd.Timestamp(t0 - (11 + LIVE_BARS + 30) * TF_S[tf], unit="s", tz="UTC").strftime("%Y-%m-%dT%H:%M:%S")
        for wait in (0, 20, 60, 120):  # the app's Binance request budget answers Busy when many symbols load at once
            time.sleep(wait)
            try:
                cache[key] = load_ohlcv(sym, tf, start)
                break
            except Exception as e:  # noqa: BLE001
                cache[key] = e
    df = cache[key]
    if isinstance(df, Exception):
        rows.append({"id": x["id"], "ok": None, "why": f"no bars {type(df).__name__}"})
        continue
    d = df[df.index <= pd.Timestamp(bar_open, unit="s", tz="UTC")].tail(LIVE_BARS)
    if len(d) < 60 or d.index[-1].timestamp() != bar_open:
        rows.append({"id": x["id"], "ok": None, "why": f"bar missing (last {d.index[-1] if len(d) else None})"})
        continue
    p = limits.for_coin(sym, d, side, kind, st["expires"], FLAGS, EXTRA)
    live = st["plan"]
    if p is None:
        rows.append({"id": x["id"], "ok": False, "why": "no plan rebuilt", "kind": kind, "side": side})
        continue
    tol = lambda a, b: abs(a - b) <= 1e-9 * max(abs(a), abs(b))  # noqa: E731
    e, sp, tg = tol(p["entry"], live["entry"]), tol(p["stop"], live["stop"]), tol(p["targets"][0], live["targets"][0])
    rows.append({"id": x["id"], "ok": e and sp and tg, "entry": e, "stop": sp, "target": tg, "level": p["level"] == st["level"],
                 "kind": kind, "side": side, "src": kind_of, "venue": sym.split(":")[0],
                 "why": "" if e and sp and tg else f"live {live['entry']},{live['stop']},{live['targets'][0]} rebuilt {p['entry']},{p['stop']},{p['targets'][0]}"})
df = pd.DataFrame(rows)
df.to_csv(OUT / "validate_live_replay.csv", index=False)
n = len(df)
df["ok"] = df["ok"].astype(object)
done = df[df.ok.notna()].astype({"ok": bool})
print(f"rebuilt {len(done)} of {n} (rest: bars not available: {int(df.ok.isna().sum())})")
print(f"limit+stop+target all match: {int(done.ok.sum())} of {len(done)}; limit {int(done.entry.sum())}, stop {int(done.stop.sum())}, "
      f"target {int(done.target.sum())}, level kind {int(done.level.sum())}")
print(done.groupby(["kind", "venue"]).ok.agg(["sum", "count"]).to_string())
bad = df[df.ok == False]  # noqa: E712
print("mismatches:", len(bad)); print(bad[["id", "why"]].head(8).to_string())
print(df[df.ok.isna()].why.value_counts().head())
