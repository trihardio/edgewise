"""IDX round 8 entry pack: the ONE holdout look of a named version. For the MAIN SESSION only; the builder never ran it.

Reads the trades pack.py saved (data/results/research/round8/entry-pack/all/<parent>--<tag>.json, and extra/ for E2's
touch flags). Holdout = signal bar before 2018-01-01 (the saved `h`). Reading fixed before the look, as in round 7:
decided on entries from 2015-01-01 (real open prices; before 2015 Yahoo's IDX open is mostly a copy of the close), on the
median of 200 reorderings of same-day entries (idx_round7_holdout.show), parent read the same way:
  ADOPT = at least 30 version trades, median account >= the parent's, median drawdown <= 1.25 x the parent's.
2009-2017 is printed but not used. For E2 / E12 the version without touch-only fills is printed too (shown, not used).

  .venv/bin/python scripts/research/round8/entry-pack/holdout_look.py <parent>--<tag> --i-am-the-main-session
  e.g. idx-52w-high-hold-v8--E1   (tags: E1 E2 E12 E3 E3b)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

if "--i-am-the-main-session" not in sys.argv:
    sys.exit("refused: the holdout look is the main session's, run it with --i-am-the-main-session")

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/research
import idx_round7_holdout as hold

RES = Path(__file__).resolve().parents[4] / "data/results/research/round8/entry-pack"


def rows(stem: str, tag: str) -> list[dict]:
    """Holdout rows of one saved run, each with its E2 touch flag (False when the run has none)."""
    ts = json.loads((RES / "all" / f"{stem}--{tag}.json").read_text())
    xf = RES / "extra" / f"{stem}--{tag}.json"
    xs = json.loads(xf.read_text()) if xf.exists() else [{}] * len(ts)
    return [{**t, "touch": bool(x.get("touch"))} for t, x in zip(ts, xs, strict=True) if t["h"]]


def show(label: str, ts: list[dict]) -> tuple[float, float]:
    if not ts:
        print(f"  {label}: no trades")
        return math.nan, math.nan
    return hold.show(label, [{k: v for k, v in t.items() if k != "touch"} for t in ts])


def main(name: str) -> None:
    stem, tag = name.rsplit("--", 1)
    assert tag in ("E1", "E2", "E12", "E3", "E3b"), f"unknown tag {tag}"
    runs = {"parent": rows(stem, "P"), tag: rows(stem, tag)}
    print(f"\n== {stem} {tag} (holdout = signal before 2018-01-01)")
    for k, ts in runs.items():
        show(f"2009-2017 {k} (not used)", ts)
    clean = {k: [t for t in ts if t["entry_time"] >= hold.CLEAN] for k, ts in runs.items()}
    pm, pdd = show("2015-2017 parent", clean["parent"])
    vm, vdd = show(f"2015-2017 {tag}", clean[tag])
    if tag in ("E2", "E12"):
        show(f"2015-2017 {tag} no touch fills (shown, not used)", [t for t in clean[tag] if not t["touch"]])
    n = len(clean[tag])
    ok = n >= 30 and vm >= pm and abs(vdd) <= 1.25 * abs(pdd)
    print(f"  VERDICT: {n} trades, median account {vm:+.1f}% vs parent {pm:+.1f}%, drawdown {abs(vdd):.1f}% vs limit "
          f"{1.25 * abs(pdd):.1f}% -> {'ADOPT' if ok else 'NOT ADOPTED'}")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not names:
        sys.exit("name a version: <parent>--<tag>")
    for nm in names:
        main(nm)
