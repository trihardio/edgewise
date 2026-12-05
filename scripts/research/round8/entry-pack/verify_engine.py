"""Round 8: the real engine's `entry.stop` against the research copy the E2 holdout looks were read on.

Runs the three adopted strategy files on the official engine (round 6 harness) and compares every trade with the
E2 run pack.py saved (same stock, same entry time): entry price, exit time and R. Prints counts and the largest
differences only (no results), so it can run over all rows.

  .venv/bin/python scripts/research/round8/entry-pack/verify_engine.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import idx_round6_harness as h6

RES = h6.ROOT / "data/results/research/round8/entry-pack"
PAIRS = [("idx-52w-high-hold-v10", "idx-52w-high-hold-v8"), ("idx-52w-high-hold-alt-v4", "idx-52w-high-hold-alt-v3"),
         ("idx-calm-uptrend-v5", "idx-calm-uptrend-v4")]

if __name__ == "__main__":
    bad = 0
    for new, parent in PAIRS:
        eng = h6.trades(str(h6.ROOT / "strategies" / f"{new}.yaml"))
        (RES / "all" / f"{new}--engine.json").write_text(json.dumps(eng))
        a = {(t["symbol"], t["entry_time"]): t for t in eng}
        b = {(t["symbol"], t["entry_time"]): t for t in json.loads((RES / "all" / f"{parent}--E2.json").read_text())}
        both = a.keys() & b.keys()
        d_entry = max((abs(a[k]["entry"] - b[k]["entry"]) for k in both), default=0.0)
        d_r = max((abs(a[k]["r"] - b[k]["r"]) for k in both), default=0.0)
        d_exit = sum(a[k]["exit_time"] != b[k]["exit_time"] for k in both)
        print(f"{new}: engine {len(a)} research {len(b)} matched {len(both)} | only engine {len(a.keys() - b.keys())} "
              f"only research {len(b.keys() - a.keys())} | max entry diff {d_entry:.6g} max R diff {d_r:.6g} exit-time diffs {d_exit}", flush=True)
        bad += len(a) != len(both) or len(b) != len(both) or d_entry > 1e-6 or d_r > 1e-6 or d_exit > 0
    sys.exit(1 if bad else 0)
