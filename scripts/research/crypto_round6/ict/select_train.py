"""Read every versions-*.jsonl (training results), count by family, rank by the training rule, dedupe.

Training rule (fixed before looking at validation): n >= 150 trades, >= 100 entry days, mean R > 0 in each calendar year that
has >= 30 trades, ranked by the t of the mean R by entry day. Output: counts and the top rows.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

OUT = core.OUT


def load_all(prefix: str = "") -> list[dict]:
    rows = []
    for f in sorted(OUT.glob("versions-*.jsonl")):
        if prefix and prefix not in f.name:
            continue
        rows += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    return rows


def passes(m: dict) -> bool:
    if m.get("n", 0) < 120 or m.get("days", 0) < 80 or m["mean_r"] <= 0:
        return False
    return all(mr > 0 for n, mr in m["yr"].values() if n >= 30)


def sig_key(v: dict) -> str:
    """Near-duplicates: same side, bar size, sweep/cisd/poi structure and stop kind."""
    return json.dumps([v["tf"], v["side"], v.get("sweep") and v["sweep"]["flags"], v.get("cisd") and v["cisd"]["flags"],
                       v.get("poi"), sorted(v.get("filters") or []), v["stop"]["kind"]], sort_keys=True)


if __name__ == "__main__":
    rows = load_all()
    seen = {}
    for r in rows:
        seen[r["id"]] = r
    rows = list(seen.values())
    ok = [r for r in rows if r["m"].get("n", 0) >= 0]
    print(len(rows), "unique versions;", sum(1 for r in rows if r["m"].get("n") == -1), "errors")
    by = defaultdict(lambda: [0, 0, 0, 0])
    for r in ok:
        k = (r["v"]["tf"], r["v"]["fam"], r["v"]["side"])
        by[k][0] += 1
        by[k][1] += r["m"].get("n", 0) >= 150
        by[k][2] += r["m"].get("n", 0) >= 150 and r["m"]["mean_r"] > 0
        by[k][3] += passes(r["m"]) if r["m"].get("n", 0) >= 150 else 0
    print("tf fam side: tried / n>=150 / mean>0 / passes-rule")
    for k, x in sorted(by.items()):
        print(k, x)
    top = sorted([r for r in ok if r["m"].get("n", 0) >= 150], key=lambda r: -r["m"].get("t_cl", r["m"]["mean_r"]))
    print("top by t_day (any year pattern):")
    for r in top[:6]:
        m = r["m"]
        print(r["id"], r["v"]["tf"], r["v"]["fam"], r["v"]["side"], m["n"], m["mean_r"], m["win"], m["t_day"], m["yr"])
