"""Pre-declared versions (written 2026-12-07 before any version was run). Each version changes its parent in the one
way its gap names (G1 stop-order entry, G2 take_early / trail on ICT, G3 loss-side exit rule, G4 Crash Rebound on 4h /
1h bars or mirrored short, G5 Squeeze with a 1h confirmation entry). Nothing here is tuned; numbers are the ones the
brief or the parent file already uses. `python versions.py` writes every spec to specs/ and versions.json (with a UTC
timestamp) to the results folder.

`level_exit`: a G3 rule that needs the level of the signal bar that opened the trade (not expressible in today's DSL,
which has no valuewhen()); the harness runs it trade by trade (run.py `run_level`). Bar-only G3 rules go in the YAML.
"""

from __future__ import annotations

import copy
import json
from datetime import UTC, datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STRAT = ROOT / "strategies"
SPECS = HERE / "specs"
OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "existing_exec"

PARENTS = {
    "LDS": ("crypto-listing-decay-short", "all"),     # fires on coins 10-24 days old: a top-100 list (30 days of
    "DON": ("crypto-trend-donchian-v7", "top100"),   # candles needed) would starve it, so its universe is every perp
    "CR": ("crypto-crash-rebound-v2", "top100"),
    "SQZ": ("crypto-squeeze-breakout", "top100"),
    "ICT": ("ict-sweep-cisd-poi-v5", "top100"),
}
CONFIRM_1H = {"tf": "1h", "within_bars": 24, "stop": "close - lowest(low, 12) + 0.1 * atr(14)"}  # = Donchian v7's


def _stop(n: int):
    def f(d: dict) -> None:
        d["entry"] = {"stop": {"within_bars": n}}
    return f


def _exit_short(rule: str):
    def f(d: dict) -> None:
        d["exit"]["exit_short_when"] = rule
    return f


def _both(*fs):
    def f(d: dict) -> None:
        for g in fs:
            g(d)
    return f


def _confirm(trigger: str):
    def f(d: dict) -> None:
        d["entry"] = {"confirm": {**CONFIRM_1H, "trigger": trigger}}
    return f


def _tf(tf: str):
    def f(d: dict) -> None:
        d["timeframe"], d["kind"] = tf, "intraday"
    return f


def _mirror_cr(d: dict) -> None:
    """Crash Rebound v2 upside down: a blow-off day, sold short; same exits mirrored (the engine mirrors partials/locks)."""
    d["short"] = {"rules": ["zscore(close, 20) > 2.0", "close_loc < 0.6", "roc(close, 7) > 20"],
                  "confluences": {"min_score": 3, "items": [
                      {"name": "Buying volume (RVOL 20 > 1.5)", "when": "rvol(20) > 1.5", "weight": 1},
                      {"name": "BTC pump (BTC up 8% in 7 bars)", "when": "btc('roc(close, 7) > 8')", "weight": 1},
                      {"name": "RSI 14 above 70", "when": "rsi(close, 14) > 70", "weight": 1},
                      {"name": "BTC below its 200-bar average", "when": "btc('close < sma(close, 200)')", "weight": 1},
                      {"name": "Upper wick (40% of the range)", "when": "(high - max(open, close)) > 0.4 * (high - low)",
                       "weight": 1}]}}
    d["long"] = None
    d["exit"]["stop"] = {"type": "expr", "value": "high - close + 0.5 * atr(14)"}
    d["exit"].pop("exit_when", None)
    d["exit"]["exit_short_when"] = "close <= mid"


def _manage(extra: dict, no_target: bool = False):
    def f(d: dict) -> None:
        d["exit"]["manage"] = {**(d["exit"].get("manage") or {}), **extra}
        if no_target:
            d["exit"]["target"] = {"type": "none"}
    return f


def _exit_both(long_rule: str, short_rule: str):
    def f(d: dict) -> None:
        d["exit"]["exit_when"], d["exit"]["exit_short_when"] = long_rule, short_rule
    return f


# id: (parent key, gap, plain statement, change, level_exit)
VERSIONS: dict[str, tuple] = {
    "LDS-G1-stop1": ("LDS", "G1", "sell stop at the signal day's low, valid the next day only", _stop(1), None),
    "LDS-G1-stop3": ("LDS", "G1", "sell stop at the signal day's low, valid 3 days", _stop(3), None),
    "LDS-G3-hi3": ("LDS", "G3", "exit at the next open after a close above the prior 3-day high",
                   _exit_short("close > prev(highest(high, 3), 1)"), None),
    "LDS-G1G3": ("LDS", "G1+G3", "LDS-G1-stop1 and LDS-G3-hi3 together",
                 _both(_stop(1), _exit_short("close > prev(highest(high, 3), 1)")), None),
    "DON-G1-stop1": ("DON", "G1", "buy stop at the signal day's high (replaces the 1h CISD wait), next day only",
                     _stop(1), None),
    "DON-G1-stop3": ("DON", "G1", "buy stop at the signal day's high, valid 3 days", _stop(3), None),
    "DON-G3-level": ("DON", "G3", "also exit after a close back below the 20-day high the trade broke out of",
                     None, ("hi20", "below")),
    "CR-G1-stop1": ("CR", "G1", "buy stop at the signal day's high, next day only", _stop(1), None),
    "CR-G1-stop3": ("CR", "G1", "buy stop at the signal day's high, valid 3 days", _stop(3), None),
    "CR-G3-newlow": ("CR", "G3", "also exit after a close below the signal day's low (a new closing low)",
                     None, ("low", "below")),
    "CR-G4-4h": ("CR", "G4", "the v2 rules unchanged on 4h bars (candidate B, D-106)", _tf("4h"), None),
    "CR-G4-1h": ("CR", "G4", "the v2 rules unchanged on 1h bars", _tf("1h"), None),
    "CR-G4-short-1d": ("CR", "G4", "v2 mirrored as a short on daily bars", _mirror_cr, None),
    "CR-G4-short-4h": ("CR", "G4", "v2 mirrored as a short on 4h bars", _both(_mirror_cr, _tf("4h")), None),
    "CR-G4-short-1h": ("CR", "G4", "v2 mirrored as a short on 1h bars", _both(_mirror_cr, _tf("1h")), None),
    "SQZ-G1-stop1": ("SQZ", "G1", "buy stop at the signal day's high, next day only", _stop(1), None),
    "SQZ-G1-stop3": ("SQZ", "G1", "buy stop at the signal day's high, valid 3 days", _stop(3), None),
    "SQZ-G3-level": ("SQZ", "G3", "also exit after a close back below the 20-day high the trade broke out of",
                     None, ("hi20", "below")),
    "SQZ-G5-cisd": ("SQZ", "G5", "wait up to 24 1h bars for a 1h bullish CISD (Donchian v7's confirmation)",
                    _confirm("cisd_bull(1)"), None),
    "SQZ-G5-bos": ("SQZ", "G5", "wait up to 24 1h bars for a 1h break of structure up (bos_up(3), D-138's other trigger)",
                   _confirm("bos_up(3)"), None),
    "ICT-G2-early": ("ICT", "G2", "take_early: leave at the next open when >= 0.5R in profit and the opposite CISD forms",
                     _manage({"take_early": {"long": "cisd_bear(2) > 0", "short": "cisd_bull(2) > 0", "min_r": 0.5}}),
                     None),
    "ICT-G2-trail": ("ICT", "G2", "ATR trail (14, 2x) from +1R, 2.5R target kept",
                     _manage({"trail": {"length": 14, "mult": 2, "after_r": 1}}), None),
    "ICT-G2-trail-notgt": ("ICT", "G2", "ATR trail (14, 2x) from +1R and no target (let winners run)",
                           _manage({"trail": {"length": 14, "mult": 2, "after_r": 1}}, no_target=True), None),
    "ICT-G3-cisd": ("ICT", "G3", "exit at the next open after an opposite CISD, at any profit or loss",
                    _exit_both("cisd_bear(2) > 0", "cisd_bull(2) > 0"), None),
    "ICT-G1-stop3": ("ICT", "G1", "stop order at the signal bar's high (long) / low (short), valid 3 bars", _stop(3), None),
}


def raw(vid: str) -> dict:
    key, _gap, _txt, change, _lvl = VERSIONS[vid]
    d = copy.deepcopy(yaml.safe_load((STRAT / f"{PARENTS[key][0]}.yaml").read_text()))
    if change:
        change(d)
    d["name"] = f"R10 {vid}"
    d["status"] = "idea"
    return d


def write_all() -> None:
    SPECS.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rec = {"written_utc": datetime.now(UTC).isoformat(timespec="seconds"), "parents": PARENTS, "versions": {}}
    for vid, (key, gap, txt, _c, lvl) in VERSIONS.items():
        p = SPECS / f"{vid}.yaml"
        p.write_text(yaml.safe_dump(raw(vid), sort_keys=False))
        rec["versions"][vid] = {"parent": key, "gap": gap, "rule": txt, "level_exit": lvl, "spec": str(p.relative_to(ROOT))}
    (OUT / "versions.json").write_text(json.dumps(rec, indent=1))
    print(len(VERSIONS), "versions written", rec["written_utc"])


if __name__ == "__main__":
    write_all()
