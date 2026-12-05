"""Crypto round 3: one bounded round of refinement of the two new signals (design data, base exits).

Protocol: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md. Changes tried: BTC stress as a gate,
a higher ATR floor, more confluences, a deeper drop, and the two signals joined ("either"). Writes specs, runs nothing.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round3_variants as v

GATE = "btc('roc(close, 24) < -3')"
EITHER = {
    "name": "Crypto Panic Reversal",
    "indicators": v.SIGNALS["sweep"]["indicators"] | v.SIGNALS["flush"]["indicators"],
    "long": {"rules": [("(low < lo48 and close > lo48 and close_loc > 0.6 and flow > 0.5) or "
                        "(drop < -2 and btc('zscore(roc(close, 4), 168) < -2'))"), "atr(14) > 0.015 * close"],
             "confluences": {"min_score": 2, "items": [
                 v.STRESS, {"name": "RSI 14 below 40", "when": "rsi(close, 14) < 40"},
                 {"name": "Strong close (top 40% of the bar)", "when": "close_loc > 0.6"},
                 {"name": "London or New York hours", "when": "hour('UTC') >= 7 and hour('UTC') < 21"}]}},
}


def make(sig: str, tag: str, *, stop: float = 4, hold: int = 48, rr: float = 3, atr: float = 0.015,
         gate: bool = False, score: int | None = None, rules: dict[str, str] | None = None) -> None:
    p = v.write(sig, f"x_{tag}", stop, hold, rr, score)
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    r = [x.replace("0.015", str(atr)) for x in d["long"]["rules"]]
    for old, new in (rules or {}).items():
        r = [x.replace(old, new) for x in r]
    d["long"]["rules"] = [*r, GATE] if gate else r
    p.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding="utf-8")


if __name__ == "__main__":
    v.SIGNALS["either"] = EITHER
    for hold in (24, 48):
        make("sweep", f"gate_t{hold}", hold=hold, gate=True)
        make("flush", f"gate_t{hold}", hold=hold, gate=True)
        make("either", f"t{hold}", hold=hold)
        make("either", f"gate_t{hold}", hold=hold, gate=True, score=1)
    for atr in (0.02, 0.025):
        make("sweep", f"atr{atr}", atr=atr)
        make("flush", f"atr{atr}", atr=atr)
        make("either", f"gate_atr{atr}", atr=atr, gate=True, score=1)
    for score in (2, 3):
        make("sweep", f"score{score}", score=score)
        make("flush", f"score{score}", score=score)
        make("either", f"gate_score{score}", score=score, gate=True)
    make("flush", "gate_deep", gate=True, rules={"drop < -2": "drop < -3"})
    make("either", "gate_s6", stop=6, rr=2, gate=True, score=1)
    print(len(list(v.OUT.glob("*_x_*.yaml"))), "refined specs")
