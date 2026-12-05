"""Design-set variants for "Crypto intraday, one more try" (2026-11-28): one stated change each from the pre-declared
Candidate A (crypto_intraday_specs/a0_base.yaml), design set only, reusing round 2's variant writer and runner.
Every variant is counted in the vault note (budget 15 specs, base included).

  .venv/bin/python -I scripts/research/crypto_intraday_variants.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2_variants as v

BASE = "scripts/research/crypto_intraday_specs/a0_base.yaml"
REGIME = ["highest(close > hi20, 60) > 0", "close > lo10", "close > ema(close, 300)", "btc('close > sma(close, 1200)')"]
TRIGGER = ["crosses_above(close, ema20)"]


def size_rule(target_atr: float) -> str:
    """The pre-declared target size rule: the target is at least +3.4% gross (about +3% net)."""
    return f"{target_atr:g} * atr(14) > 0.034 * close"


v.SPECS = Path(__file__).resolve().parent / "crypto_intraday_specs"
v.FAMILIES["intraday"] = (BASE, {
    "a1_stop1": [("exit.stop.mult", 1.0), ("long.rules", REGIME + TRIGGER + [size_rule(3.0)])],
    "a2_stop2": [("exit.stop.mult", 2.0), ("long.rules", REGIME + TRIGGER + [size_rule(6.0)])],
    "a3_rr25": [("exit.target.value", 2.5), ("long.rules", REGIME + TRIGGER + [size_rule(3.75)])],
    "a4_time6": [("exit.time_stop_bars", 6)],
    "a5_noconf": [("long.confluences.min_score", 0)],
    "a6_hi6": [("long.rules", REGIME + ["close > prev(highest(high, 6), 1)", "highest(close < ema20, 6) > 0",
                                        size_rule(4.5)])],
    "a7_ema600": [("long.rules", [*REGIME[:2], "close > ema(close, 600)", REGIME[3], *TRIGGER, size_rule(4.5)])],
})

if __name__ == "__main__":
    only = set(sys.argv[1:])
    print(v.line("A0", v.run(v.ROOT / BASE, ["design"])["design"]))
    for p in v.write("intraday"):
        if only and p.stem not in only:
            continue
        res = v.run(p, ["design"])
        print(v.line(p.stem, res.get("design", res)))
