"""Part A book: the bot's live path on history as a demo account (Rp 100 m), fired setups at 1% and near-misses at
the bot's low size 0.3% (D-193), against fired only, by window, 1x and 2x costs. Median of 20 same-day orders
(fewer than 200: 50k-trade books; shortcut stated in the report). No lot rounding (Part A rows carry no price).

  .venv/bin/python scripts/research/round16/w3_idx/a_book.py
"""
from __future__ import annotations

import json

import pandas as pd

import a_analyze as A
import w3common as K


def main() -> None:
    out = {}
    for tf, loader in (("1d", A.load_daily), ("1h", A.load_hourly)):
        t = A.label(loader())
        if tf == "1h":
            t["entry_day"], t["exit_day"] = pd.to_datetime(t["entry_time"]).dt.tz_localize(None).dt.normalize(), \
                pd.to_datetime(t["exit_time"]).dt.tz_localize(None).dt.normalize()
        for k in (1.0, 2.0):
            live = A.one_a_stock(t[t["kind"].isin(["F", "LIVE"]) & (t["k"] == k)])
            live = live.assign(stop_frac=live["stop_pct"] / 100, risk=(live["kind"] == "F").map({True: 0.01, False: 0.003}))
            for per in ("design", "validation"):
                x = live[live["period"] == per]
                for name, sub in (("fired+NM (live)", x), ("fired only", x[x["kind"] == "F"]),
                                  ("fired+NM >=1bn", x[x["value20"] >= 1e9]),
                                  ("fired >=5bn", x[(x["kind"] == "F") & (x["value20"] >= 5e9)])):
                    out[f"{tf}|{per}|{k:g}x|{name}"] = K.demo(sub, draws=20, lots=False) | {"trades": len(sub)}
                    print(tf, per, f"{k:g}x", name, out[f"{tf}|{per}|{k:g}x|{name}"], flush=True)
    (K.OUT / "a_book.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
