"""Crypto round 3: the one holdout look of Crash Rebound v2 (round 2's holdout, the same coins and window as its parent).

v1 is run beside v2 only to check that this call reproduces round 2's published v1 figures; v1's look was taken then.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2 as r2

if __name__ == "__main__":
    parent, new = "strategies/crypto-crash-rebound.yaml", "strategies/crypto-crash-rebound-v2.yaml"
    digest = hashlib.sha1(Path(new).read_text().encode()).hexdigest()[:12]
    looks = json.loads(r2.LOOKS.read_text())
    if digest in looks:
        sys.exit(f"already looked at this version on {looks[digest]['at']}")
    coins, start = r2.seen_of("crypto-crash-rebound", "swing")
    members = r2.pit.pit_members()
    universe = sorted(coins | {s for v in members.values() for s in v})
    looks[digest] = {"spec": new, "at": datetime.now(UTC).isoformat(timespec="seconds"), "sets": ["holdout"]}
    r2.LOOKS.write_text(json.dumps(looks, indent=1))
    span = (r2.SEEN_END - r2.ARCHIVE_START).days / 365.25
    for name, path in (("v1", parent), ("v2", new)):
        t = r2.all_trades(path, "swing", universe, "2017-08-01")
        seen, mem = r2.seen_mask(t, coins, start), r2.member_mask(t, members)
        v = r2.evaluate(t[mem & ~seen], t[seen & mem], "swing", span)
        print(f"{name} holdout n {v['trades']} ({v['per_year']}/y) win {v['win_pct']}% R {v['exp_r']} pf {v['pf']} x2 {v['x2_r']} "
              f"demo {v['demo_pct']}% dd {v['demo_dd']} avgwin {v['avg_win_pct']}% grade {v['grade']} ({v['score']}) | {'; '.join(v['reasons'][:2])}")
        print("   years " + " ".join(f"{y['year']}:{y['trades']}/{y['exp_r']}" for y in v["years"]))
