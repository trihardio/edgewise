"""IDX round 7 (2026-12-05): the pre-declared variants of each live daily strategy, DESIGN SET ONLY.

Protocol: vault/30-Research/2026-12-05 IDX strategies round 7, trade anatomy.md. The same 11 variants for each parent:
  A20 A15  ATR stop 2.0 / 1.5 (parents 3.0)                       "smaller SL"
  B40      ATR stop 4.0                                           "SL hunts"
  C25 C50  entry.limit 0.25 / 0.5 of the way to the stop, 5 bars   "better entries"
  D3a D3b D5a D5b  enter K (3, 5) sessions after the signal if no low went more than d (a 0.25, b 0.5) of the stop
           distance below the signal close                        "early entries"
  Et El    2 ATR(22) trail after +3R / lock +1R at +3R and +3R at +5R   "higher TP", give-back
  V0       check only: the parent rebuilt on its `sig` indicator must give the parent's own trades
  W1 W2    (added after A-E, run with --only=W1,W2 on a parent whose 2 ATR stop was kept) the 2 ATR stop plus a third
           sold at +1.5R / half sold at +2R, stop to break-even there                 "high win rate"
Variant files go to scripts/research/idx_round7_specs/ (never strategies/, so no app grade is touched). Holdout trades
are dropped before any figure is computed. Results are saved to idx_round7_specs/design.json; a saved tag is not rerun.

  .venv/bin/python scripts/research/idx_round7_variants.py [parent.yaml ...] [--only A20,D5a]
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h6

from edgewise.backtest import batch, engine, pumps
from edgewise.strategies.spec import load_spec

OUT = Path(__file__).resolve().parent / "idx_round7_specs"
SAVE = OUT / "design.json"
PARENTS = ["idx-52w-high-hold-v8", "idx-52w-high-hold-alt-v3", "idx-calm-uptrend-v4", "idx-elliott-wave3-swing-v11",
           "idx-foreign-accumulation", "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep"]
YEARS = 8.9  # design set: 2018-01-01 to 2026-11-27


def sig_expr(d: dict) -> str:
    """The parent's whole entry (rules and confluence score) as one expression, so it can be read K bars later."""
    parts = [f"({r})" for r in d["long"]["rules"]]
    conf = d["long"].get("confluences") or {}
    if float(conf.get("min_score", 0)) > 0:
        parts.append("(" + " + ".join(f"{i.get('weight', 1)} * ({i['when']})" for i in conf["items"]) + f") >= {conf['min_score']}")
    return " and ".join(parts)


def on_sig(d: dict, rules: list[str]) -> dict:
    d["indicators"]["sig"] = sig_expr(d)
    d["long"]["rules"], d["long"]["confluences"] = rules, {"min_score": 0, "items": []}
    return d


def variants(parent: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}

    def new(tag: str) -> dict:
        out[tag] = copy.deepcopy(parent)
        out[tag]["name"] = f"{parent['name']} [r7 {tag}]"
        return out[tag]

    stop = parent["exit"]["stop"]
    assert stop["type"] == "atr" and float(stop["mult"]) == 3.0, "every parent has a 3 ATR stop"
    for tag, m in (("A20", 2.0), ("A15", 1.5), ("B40", 4.0)):
        new(tag)["exit"]["stop"]["mult"] = m
    for tag, at in (("C25", 0.25), ("C50", 0.5)):
        new(tag)["entry"] = {"limit": {"at": at, "within_bars": 5}}
    for k in (3, 5):
        for s, depth in (("a", 0.25), ("b", 0.5)):
            on_sig(new(f"D{k}{s}"), [f"prev(sig, {k})", f"lowest(low, {k}) > prev(close, {k}) - {depth * 3.0} * prev(atr({stop['length']}), {k})"])
    manage = parent["exit"].get("manage") or {}
    new("Et")["exit"]["manage"] = {**manage, "trail": {"length": 22, "mult": 2, "after_r": 3}}
    new("El")["exit"]["manage"] = {**manage, "lock": [{"at_r": 3, "to_r": 1}, {"at_r": 5, "to_r": 3}]}
    on_sig(new("V0"), ["sig"])
    # family W (run by name only, on a parent whose 2 ATR stop was kept): win-rate exits on top of the 2 ATR stop
    for tag, at, pct in (("W1", 1.5, 33), ("W2", 2.0, 50)):
        w = new(tag)
        w["exit"]["stop"]["mult"] = 2.0
        w["exit"]["manage"] = {**manage, "partials": [{"at_r": at, "pct": pct}], "breakeven_at_r": at}
    return out


def check_loads(path: Path) -> None:
    """One stock outside the pool, so a spec the engine refuses raises here instead of giving a silent 0 trades."""
    cap, soft = (int(batch.MODES[h6.MODE][k]) for k in ("cap_days", "soft_days"))
    engine.run(batch.stock_spec(load_spec(str(path)), h6.MODE, "IDX:BBCA", cap, pumps.filter_rules("idx", 1), soft), h6.bars("IDX:BBCA"), "IDX:BBCA")


def design(path: Path) -> dict:
    f = h6.figures([t for t in h6.trades(str(path)) if not t["h"]], path.stem)
    f["per_year"] = round(f["trades"] / YEARS, 1) if f.get("trades") else 0
    return f


def main(argv: list[str]) -> None:
    only = next((a.split("=", 1)[1].split(",") for a in argv if a.startswith("--only=")), None)
    parents = [a for a in argv if not a.startswith("--")] or PARENTS
    OUT.mkdir(exist_ok=True)
    saved = json.loads(SAVE.read_text()) if SAVE.exists() else {}
    for p in parents:
        stem = Path(p).stem
        src = h6.ROOT / "strategies" / f"{stem}.yaml"
        todo = {"P": None, **variants(yaml.safe_load(src.read_text()))}
        for tag, d in todo.items():
            key = f"{stem}|{tag}"
            if (only and tag not in only and tag != "P") or (not only and tag[0] == "W") or key in saved:
                continue
            path = src if d is None else OUT / f"{stem}--{tag}.yaml"
            if d is not None:
                path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=200))
            check_loads(path)
            saved[key] = design(path)
            SAVE.write_text(json.dumps(saved, indent=1))
            print(f"{tag:4} {h6.fmt(saved[key])} | {saved[key]['per_year']}/yr", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
