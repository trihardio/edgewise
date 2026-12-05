"""Round 8 entry pack, self-attack: E2 versions if every non-gap buy-stop fill pays one more IDX tick (design rows only).

The engine charges 10 bps slippage, but one IDX tick is 0.2-0.5% of the price in the Rp 200-2,000 bands, and a triggered
buy stop on a thin book may fill a tick above the stop price. Penalty per non-gap fill: entry + 1 tick (plus the 10 bps
and the 0.15% buy fee on it), stop distance unchanged. Conservative: the real stop would move up a tick too, which gives
the tick back on stop exits; here every trade keeps the whole loss.

  .venv/bin/python scripts/research/round8/entry-pack/tick_stress.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pack

from edgewise.screener.hunt import idx_tick


def worse(t: dict) -> dict:
    if t["x"]["gap"]:
        return t
    de = idx_tick(t["x"]["sp"]) * 1.001 * 1.0015  # extra cost per share: tick, slippage, buy fee
    dist = t["entry"] - t["stop"]
    return {**t, "r": t["r"] - de / dist, "pct": (t["pct"] * t["entry"] - 100 * de) / (t["entry"] + de)}


if __name__ == "__main__":
    for name in sys.argv[1:] or ["idx-52w-high-hold-v8--E2", "idx-52w-high-hold-alt-v3--E2", "idx-52w-high-hold-alt-v3--E12",
                                 "idx-calm-uptrend-v4--E2", "idx-calm-uptrend-v4--E12", "idx-turtle-breakout-sweep--E2"]:
        stem, tag = name.rsplit("--", 1)
        p, v = pack.figs(pack.load(stem, "P")), pack.figs([worse(t) for t in pack.load(stem, tag)])
        f = pack.fails(v, p)
        print(f"{name}: +1 tick: exp {v['exp_r']:+.3f}R acct {v['demo_med']:+.0f}% (parent p75 {p['demo_p75']:+.0f}%) "
              f"dd {v['dd_med']:.1f}% ex21/25 {v['calm_med']:+.0f}% (parent {p['calm_med']:+.0f}%) -> "
              + ("KEEP" if not f else "no: " + "; ".join(f)))
