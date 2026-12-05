"""IDX round 9 concepts: the ONE holdout look of a named version. For the MAIN SESSION only; the builder never ran it.

Reads the trades concepts.py saved (data/results/research/round9/idx-concepts/all/<parent>--<tag>.json); the parent is
the official engine's run of the parent YAML (`--P`). Holdout = signal bar before 2018-01-01 (the saved `h`), read on
entries from 2015-01-01 (before 2015 Yahoo's IDX open is mostly a copy of the close). Rule fixed in the round 9 brief,
read on the median of 200 reorderings of same-day entries, seed 7 (idx_round7_holdout.show), parent read the same way:
  ADOPT = at least 30 version trades, median account >= the parent's, median drawdown <= 1.25 x the parent's.
One look per version; a fail is final.

  .venv/bin/python scripts/research/round9/idx-concepts/holdout_look.py <parent>--<tag> --i-am-the-main-session
  e.g. idx-52w-high-hold-v10--J1   (tags: J1 J1b J2 V1 G1, or a combination such as J1+V1)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if "--i-am-the-main-session" not in sys.argv:
    sys.exit("refused: the holdout look is the main session's, run it with --i-am-the-main-session")

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/research
import idx_round7_holdout as hold

RES = Path(__file__).resolve().parents[4] / "data/results/research/round9/idx-concepts"
PARENTS = ("idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5")
TAGS = {"J1", "J1b", "J2", "V1", "G1"}


def rows(stem: str, tag: str) -> list[dict]:
    f = RES / "all" / f"{stem}--{tag}.json"
    print(f"  {f.name} sha256 {hashlib.sha256(f.read_bytes()).hexdigest()[:16]}")
    return [t for t in json.loads(f.read_text()) if t["h"] and t["entry_time"] >= hold.CLEAN]


def main(name: str) -> None:
    stem, tag = name.rsplit("--", 1)
    assert stem in PARENTS, f"unknown parent {stem}"
    assert set(tag.split("+")) <= TAGS, f"unknown tag {tag}"
    print(f"\n== {stem} {tag} (holdout = signal before 2018-01-01, entries 2015-2017)")
    p, v = rows(stem, "P"), rows(stem, tag)
    pm, pdd = hold.show("2015-2017 parent", p)
    if not v:
        print("  VERDICT: 0 trades -> NOT ADOPTED")
        return
    vm, vdd = hold.show(f"2015-2017 {tag}", v)
    ok = len(v) >= 30 and vm >= pm and abs(vdd) <= 1.25 * abs(pdd)
    print(f"  VERDICT: {len(v)} trades, median account {vm:+.1f}% vs parent {pm:+.1f}%, drawdown {abs(vdd):.1f}% vs limit "
          f"{1.25 * abs(pdd):.1f}% -> {'ADOPT' if ok else 'NOT ADOPTED'}")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not names:
        sys.exit("name a version: <parent>--<tag>")
    for nm in names:
        main(nm)
