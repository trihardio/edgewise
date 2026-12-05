"""IDX round 7, family G (2026-12-05): do trades confirmed by another strategy do better? DESIGN SET ONLY.

Protocol: vault/30-Research/2026-12-05 IDX strategies round 7, trade anatomy.md. A trade of strategy S is "linked"
when another of the seven strategies entered the same stock in the 30 days up to S's entry, or held it that day.
A screen on finished trade lists (close to, not the same as, an entry rule): a link that passes is rebuilt as a real
rule before anything else. Also prints all seven strategies on one demo account. Holdout trades are dropped first.

  .venv/bin/python scripts/research/idx_round7_links.py
"""
from __future__ import annotations

import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h6
from idx_round7_variants import PARENTS

from edgewise.backtest import batch

WINDOW = 30 * 86_400


def main() -> None:
    ts = {p: [t for t in h6.trades(str(h6.ROOT / "strategies" / f"{p}.yaml")) if not t["h"]] for p in PARENTS}
    by_stock: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    for p, rows in ts.items():
        for t in rows:
            by_stock[t["symbol"]].append((p, t["entry_time"], t["exit_time"]))

    def partners(p: str, t: dict) -> set[str]:
        e = t["entry_time"]
        return {q for q, e2, x2 in by_stock[t["symbol"]] if q != p and e2 <= e and (e - e2 <= WINDOW or x2 >= e)}

    def fig(rows: list[dict]) -> str:
        if not rows:
            return "none"
        return f"n {len(rows)}, win {100 * sum(t['r'] > 0 for t in rows) / len(rows):.1f}%, avg {st.fmean(t['r'] for t in rows):+.3f}R"

    for p, rows in ts.items():
        link = [(t, partners(p, t)) for t in rows]
        print(f"\n== {p}: all {fig(rows)}")
        print(f"   linked to any other: {fig([t for t, q in link if q])}   | alone: {fig([t for t, q in link if not q])}")
        for q in PARENTS:
            sub = [t for t, qs in link if q in qs]
            if q != p and len(sub) >= 30:
                print(f"   with {q}: {fig(sub)}")
    # one account running all seven: a stock already held by one strategy is not bought again by another
    union, held = [], {}
    for t in sorted((t for rows in ts.values() for t in rows), key=lambda t: (t["entry_time"], t["symbol"])):
        if held.get(t["symbol"], 0) < t["entry_time"]:
            union.append(t)
            held[t["symbol"]] = t["exit_time"]
    for name, pool in (("all seven on one account", union), *((p, rows) for p, rows in ts.items())):
        d = batch.demo_account(sorted(pool, key=lambda t: t["exit_time"]), batch.IDX_EQUITY, 100, "idx") or {}
        print(f"demo {name}: {d.get('return_pct')}% (dd {d.get('max_drawdown_pct')}%, {d.get('taken')} of {len(pool)} taken)")


if __name__ == "__main__":
    main()
