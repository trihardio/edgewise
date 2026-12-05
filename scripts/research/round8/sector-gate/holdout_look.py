"""Round 8 sector gate: the ONE holdout look of a named version. For the MAIN session only (builders never run it).

Reading fixed before any look (same as round 7): decided on 2015-2017 entries only (real open prices), each figure the
median of 200 reorderings of same-day entries, the parent read the same way from its saved run:
  ADOPT only if  median demo >= the parent's  and  median drawdown <= 1.25 x the parent's  and  at least 30 trades.
2009-2017 is printed as shown-not-used. Reads the runs saved by run_gate.py (data/results/research/round8/sector-gate/all/),
so nothing is rerun and the trades are the ones the design verdict was read on.

  .venv/bin/python "scripts/research/round8/sector-gate/holdout_look.py" idx-52w-high-hold-alt-v3:S3 --i-am-the-main-session
"""
from __future__ import annotations

import sys

if "--i-am-the-main-session" not in sys.argv[1:]:
    sys.exit("refused: the holdout look is the main session's; pass --i-am-the-main-session if that is you")

import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/research
import idx_round6_harness as h6
import idx_round7_holdout as hold

ALL = h6.ROOT / "data" / "results" / "research" / "round8" / "sector-gate" / "all"


def look(stem: str, tag: str) -> None:
    print(f"\n== {stem} {tag}")
    runs = {name: [t for t in json.loads((ALL / f"{stem}--{name}.json").read_text()) if t["h"]] for name in ("P", tag)}
    for name, ts in runs.items():
        hold.show(f"2009-2017 {name} (shown, not used)", ts)
    clean = {name: [t for t in ts if t["entry_time"] >= hold.CLEAN] for name, ts in runs.items()}
    if not all(clean.values()):  # hold.show needs at least one trade
        print(f"  VERDICT: 2015-2017 trades P {len(clean['P'])}, {tag} {len(clean[tag])} -> NOT ADOPTED")
        return
    (pm, pdd), (vm, vdd) = (hold.show(f"2015-2017 {name}", clean[name]) for name in ("P", tag))
    n = len(clean[tag])
    ok = n >= 30 and vm >= pm and abs(vdd) <= 1.25 * abs(pdd)
    print(f"  VERDICT: {n} trades, median demo {vm:+.1f}% vs parent {pm:+.1f}%, median drawdown {abs(vdd):.1f}% vs limit "
          f"{1.25 * abs(pdd):.1f}% -> {'ADOPT' if ok else 'NOT ADOPTED'}")


if __name__ == "__main__":
    for pair in (a for a in sys.argv[1:] if not a.startswith("--")):
        look(*pair.split(":"))
