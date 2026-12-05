"""Round 8, sector gate (hypothesis H-S), steps 3-4: the gate as a REAL entry rule through the official engine.

Fixed before any run. For each parent in idx_round7_variants.PARENTS (the seven live daily strategies):
  P    the parent file as it is
  T    parent + rule `r8gate("T")` (true on every bar of the stock): must give the parent's design trades exactly,
       which proves the hook (gate.py) works in the workers and changes nothing else
  S3   parent + rule `r8gate("S3")`: the stock's sector ranks in the top 3 at the signal close
  S5   parent + rule `r8gate("S5")`: top 5, the only alternative (S3 keeps about a third of the trades)
  OWN  parent + rule `r8gate("OWN")`: the stock's own 126-session return in the top third of that day's liquid stocks
       (step 5: if this does as well, the sector adds nothing), shown, not eligible
  S3x / S5x  the kept S version with the stock's own return left out of its sector's mean (command `x`), shown only
The rule is appended to long.rules, so it is a rule (not a confluence); stop, exits and hold are the parent's. Files go to
specs/ beside this script (never strategies/). Every trade of every run, holdout rows included, is saved to
data/results/research/round8/sector-gate/all/<stem>--<tag>.json and never opened here; a saved run is not rerun.

Judged on DESIGN trades only (entries from 2018-01-01), each figure the median of 200 reorderings of same-day entries
(idx_round7_confirm.orders), against the parent run here. KEPT only if all hold (the round 8 brief's rule):
  1 median demo >= the parent's 75th percentile   2 median drawdown <= 1.25 x the parent's   3 at least 100 design trades
  4 expectancy >= +0.15R, profit factor >= 1.3, and the two "carried by a few stocks" tests (p05 and without the top
    stock, both > 0) if the parent passes them   5 without 2021 and 2025 entries, median demo >= the parent's
(Round 7 also asked for 0.6 x the parent's trades a year; the brief does not, so it is printed, not applied.)

  .venv/bin/python "scripts/research/round8/sector-gate/run_gate.py" run
  .venv/bin/python "scripts/research/round8/sector-gate/run_gate.py" x idx-52w-high-hold-alt-v3:S3 [...]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # scripts/research
import gate  # noqa: F401  first: installs r8gate here and in every spawn worker (they import this file)
import idx_round6_harness as h6
import idx_round7_confirm as rc
from idx_round7_variants import PARENTS, check_loads

OUT = h6.ROOT / "data" / "results" / "research" / "round8" / "sector-gate"
ALL, SPECS = OUT / "all", HERE / "specs"


def spec_path(stem: str, tag: str) -> Path:
    src = h6.ROOT / "strategies" / f"{stem}.yaml"
    if tag == "P":
        return src
    d = yaml.safe_load(src.read_text())
    d["long"]["rules"].append(f'r8gate("{tag}")')
    d["name"] = f"{d['name']} [r8 sector {tag}]"
    path = SPECS / f"{stem}--{tag}.yaml"
    path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=200))
    return path


def get(stem: str, tag: str) -> list[dict]:
    f = ALL / f"{stem}--{tag}.json"
    if f.exists():
        return json.loads(f.read_text())
    path = spec_path(stem, tag)
    check_loads(path)
    t0 = time.monotonic()
    ts = h6.trades(str(path))
    f.write_text(json.dumps(ts))
    print(f"    ran {stem} {tag} [{time.monotonic() - t0:.0f}s]", flush=True)
    return ts


def fails(v: dict, p: dict) -> list[str]:
    out = []
    if v["demo_med"] < p["demo_p75"]:
        out.append("1 demo not above the parent's 75th percentile")
    if v["dd_med"] > 1.25 * p["dd_med"]:
        out.append("2 drawdown")
    if v["trades"] < 100:
        out.append("3 under 100 trades")
    if v["exp_r"] < 0.15 or v["pf"] < 1.3 or (p["robust"] and not v["robust"]):
        out.append("4 gates")
    if v["calm_med"] < p["calm_med"]:
        out.append("5 no gain without 2021 and 2025")
    return out


def same_design(a: list[dict], b: list[dict]) -> tuple[bool, int]:
    """Design trades only (holdout rows are not compared)."""
    def key(t: dict) -> tuple:
        return t["symbol"], t["entry_time"]
    x, y = sorted((t for t in a if not t["h"]), key=key), sorted((t for t in b if not t["h"]), key=key)
    return x == y, len(x)


def show(stem: str, tags: tuple[str, ...], shown: tuple[str, ...]) -> dict:
    saved = json.loads((OUT / "design.json").read_text()) if (OUT / "design.json").exists() else {}
    res = {tag: rc.design(get(stem, tag)) for tag in tags}
    print(f"\n== {stem}", flush=True)
    for tag, x in res.items():
        ratio = f" ({x['trades'] / res['P']['trades']:.0%} of P)" if tag != "P" else ""
        why = "" if tag == "P" else "   shown only" if tag in shown else \
            "   " + ("KEPT" if not fails(x, res["P"]) else "no: " + "; ".join(fails(x, res["P"])))
        print(rc.line(tag, x) + ratio + why, flush=True)
        saved[f"{stem}|{tag}"] = x
    (OUT / "design.json").write_text(json.dumps(saved, indent=1))
    return res


def run() -> None:
    ALL.mkdir(parents=True, exist_ok=True)
    SPECS.mkdir(exist_ok=True)
    for stem in PARENTS:
        ok, n = same_design(get(stem, "P"), get(stem, "T"))
        print(f"\n{stem}: gate T (all true) gives the parent's {n} design trades exactly: {ok}", flush=True)
        assert ok, "the hook changed the trades: stop"
        show(stem, ("P", "S3", "S5", "OWN"), ("OWN",))


def x(pairs: list[str]) -> None:
    for pair in pairs:
        stem, tag = pair.split(":")
        show(stem, ("P", tag, f"{tag}x"), (f"{tag}x",))


if __name__ == "__main__":
    {"run": lambda: run(), "x": lambda: x(sys.argv[2:])}[sys.argv[1]]()
