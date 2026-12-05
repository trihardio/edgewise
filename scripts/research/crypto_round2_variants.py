"""Design-set variants for crypto round 2: each is a copy of a parent YAML with one stated change, written to
scripts/research/crypto_round2_specs/<name>.yaml and run on the design set only (no holdout). One line per variant.

  .venv/bin/python -I scripts/research/crypto_round2_variants.py donchian
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPECS = Path(__file__).resolve().parent / "crypto_round2_specs"
PY = str(ROOT / ".venv" / "bin" / "python")


def _set(d: dict, path: str, value) -> None:
    keys = path.split(".")
    for k in keys[:-1]:
        d = d.setdefault(k, {})
    d[keys[-1]] = value


# family -> parent file -> {variant name: [(dotted path, value), ...]} ; every entry is one counted variant
FAMILIES: dict[str, tuple[str, dict[str, list[tuple[str, object]]]]] = {
    "donchian": ("strategies/crypto-trend-donchian-v2.yaml", {
        "dv2_exit20": [("indicators.lo10", "prev(donchian_lower(20), 1)")],
        "dv2_stop2atr": [("exit.stop.mult", 2.0)],
        "dv2_stop1.5atr": [("exit.stop.mult", 1.5)],
        "dv2_btcexit": [("exit.exit_when", "close < lo10 or btc('close < sma(close, 200)')")],
        "dv2_btc50": [("long.rules", ["close > hi20", "close > ema100", "btc('sma(close, 50) > sma(close, 200)')"])],
        "dv2_trail": [("exit.manage", {"trail": {"length": 14, "mult": 4.0, "after_r": 2.0}}),
                      ("indicators.lo10", "prev(donchian_lower(20), 1)")],

        # round 2 (after round 1: tighter stops and the BTC exit each raised the demo return)
        "dv2_s2_btcexit": [("exit.stop.mult", 2.0),
                           ("exit.exit_when", "close < lo10 or btc('close < sma(close, 200)')")],
        "dv2_s15_btcexit": [("exit.stop.mult", 1.5),
                            ("exit.exit_when", "close < lo10 or btc('close < sma(close, 200)')")],
    }),
    # the same bet as Donchian v2: only the change that helped there, tested once on each
    "pullback": ("strategies/crypto-trend-pullback.yaml", {
        "pb_btcexit": [("exit.exit_when", "close < lo10 or btc('close < sma(close, 200)')")],
    }),
    "squeeze": ("strategies/crypto-squeeze-breakout.yaml", {
        "sq_s15_btcexit": [("exit.stop.mult", 1.5),
                           ("exit.exit_when", "close < lo10 or btc('close < sma(close, 200)')")],
    }),
    # rare event, mean reversion: let the rebound run longer, or take more flushes
    "crash": ("strategies/crypto-crash-rebound.yaml", {
        "cr_exit50": [("indicators.mid", "sma(close, 50)")],
        "cr_drop15": [("long.rules", ["zscore(close, 20) < -2.0", "close_loc > 0.4", "roc(close, 7) < -15"])],
    }),
}


def write(family: str) -> list[Path]:
    parent, variants = FAMILIES[family]
    base = yaml.safe_load((ROOT / parent).read_text())
    SPECS.mkdir(exist_ok=True)
    out = []
    for name, patch in variants.items():
        d = copy.deepcopy(base)
        d["name"] = f"{d['name']} [{name}]"
        d["status"] = "research"
        for path, value in patch:
            _set(d, path, value)
        p = SPECS / f"{name}.yaml"
        p.write_text(f"# design-set variant of {parent}: {patch}\n" + yaml.safe_dump(d, sort_keys=False))
        out.append(p)
    return out


def run(path: Path, sets: list[str]) -> dict:
    r = subprocess.run([PY, "-I", str(ROOT / "scripts/research/crypto_round2.py"), str(path), "--sets", *sets,
                        "--json", "--label", "variant"], check=False, capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        return {"error": r.stderr.strip().splitlines()[-1][:200]}
    return json.loads(r.stdout.strip().splitlines()[-1])


def line(name: str, v: dict) -> str:
    if "error" in v:
        return f"{name:18s} ERROR {v['error']}"
    return (f"{name:18s} n {v['trades']:4d} ({v['per_year']}/y) win {v['win_pct']}% exp {v['exp_r']} pf {v['pf']} "
            f"x2 {v['x2_r']} demo {v['demo_pct']}% dd {v['demo_dd']} took {v['demo_taken']} avgwin {v['avg_win_pct']} "
            f"hit {v['hit_pct']}%")


if __name__ == "__main__":
    fam = sys.argv[1]
    only = set(sys.argv[2:])
    parent = FAMILIES[fam][0]
    print(line("PARENT", run(ROOT / parent, ["design"])["design"]))
    for p in write(fam):
        if only and p.stem not in only:
            continue
        res = run(p, ["design"])
        print(line(p.stem, res.get("design", res)))
