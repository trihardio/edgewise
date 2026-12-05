"""Round 8, listing coverage: the main session's ONE holdout look at hypothesis H-L.

The FROZEN Listing Decay Short (strategies/crypto-listing-decay-short.yaml, unchanged: short a down day at age 10-24,
stop max(5-bar high - close, 5% of close), 2R target, half at 1R and break-even, 60-bar time stop, fee 0.1% a side,
slippage 0.1%, funding real where a series exists else flat 0.03%/day) with the listing date defined per group:
  B-spot-first, B-perp-first (with B-perp-only = no spot pair by the perp's day 3, B-perp-first-sim = spot within
  3 days), Y-new (Bybit listings of coins not on Binance by the Bybit listing - 3 days; with Y-new-same-time,
  Y-new-bybit-first, Y-new-no-binance), Y-old (Bybit listings of coins already on Binance: the placebo).
Decisions (signal closes) from 2024-07-01 to 2026-11-27 (bars < 2026-11-28); trades still open at the end are marked at
the last close and counted in `open_at_cut`. Controls: every day at age 10-24; same signal day on a random Binance perp
more than 24 days past its first Binance bar (200 draws). Same table as the design run (study.py, design_results.json).
Pipeline: holdout_lib.run (window_check.py showed it reproduces the design table exactly on bars < 2024-07-01).

Refuses to run without --i-am-the-main-session. Refuses if any frozen dependency changed (sha256 below). One look per
file sha256, logged in data/results/research/round8/listing-coverage/holdout/looks.json BEFORE any data is read; a second
look is refused. Fetches politely (cached, spaced, Binance through the app's shared budget); expect about 30 minutes.

  .venv/bin/python -I scripts/research/round8/listing-coverage/holdout_look.py --i-am-the-main-session
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
END = "2026-11-28"          # exclusive: the last daily bar is 2026-11-27 (closed), as in the round-7 look
D0 = "2024-07-01"           # first decision day of the holdout
OUT = ROOT / "data" / "results" / "research" / "round8" / "listing-coverage" / "holdout"
DEPS = {
    "scripts/research/round8/listing-coverage/holdout_lib.py": "f5055e110d95b01b3d5724975e7d9dd88f8301c48e77c138e5da088642b204f0",
    "scripts/research/round8/listing-coverage/study.py": "459ac2989380ad18defe527ab9fd486b44d498f760f2a92acd46091993121d1a",
    "scripts/research/round8/listing-coverage/common.py": "8e0a630684ae1a77e12bebdf72a4d8209b3b4977175bac24ad2ae8ad99ef5a55",
    "scripts/research/round8/listing-coverage/net.py": "276a2f0b4398828bf2d34e0b32babb411e47acc7de84613a09b21a6521924ca3",
    "scripts/research/round8/listing-coverage/binance_events.py": "ce662e5d893b31d94a82b81f1753a950aa2177c38d07a711dcecd7b058a9cc12",
    "scripts/research/round8/listing-coverage/bybit_fetch.py": "606092e40c01467fb391241e1d0f94ad193333bc1ddb767150168b01fa26a247",
    "scripts/research/crypto_round7/listing/sim.py": "4bc4f582be940ef97484c4b119f2029bac93f5ffb76c4b495720ca7d2c83cdd8",
    "scripts/research/crypto_round7/listing/lib.py": "26a7995397d22bf85fae29b8d42f208eefc63cead02f79f5444634c1641dfcc2",
    "data/results/research/round8/listing-coverage/bybit_instruments.parquet": "3e6fa68708a33596e7df2b37943b9f594b19445b75bb22394779cdd25612e09a",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--i-am-the-main-session", action="store_true", dest="main_session")
    a = ap.parse_args()
    if not a.main_session:
        sys.exit("refused: this is the one holdout look; only the main session runs it (--i-am-the-main-session)")
    bad = [k for k, v in DEPS.items() if sha(ROOT / k) != v]
    if bad:
        sys.exit(f"refused: frozen dependencies changed: {bad}")
    me = sha(Path(__file__))
    OUT.mkdir(parents=True, exist_ok=True)
    looks_f = OUT / "looks.json"
    looks = json.loads(looks_f.read_text()) if looks_f.exists() else []
    if any(x["sha256"] == me for x in looks):
        sys.exit(f"refused: this file (sha256 {me}) already had its look: {looks_f}")
    looks.append({"sha256": me, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "end": END, "d0": D0, "deps": DEPS})
    looks_f.write_text(json.dumps(looks, indent=1))          # logged BEFORE any data is read
    print("look logged:", me, flush=True)

    sys.path.insert(0, str(HERE))
    import holdout_lib as H  # noqa: E402
    import pandas as pd  # noqa: E402
    res = H.run(pd.Timestamp(END, tz="UTC"), pd.Timestamp(D0, tz="UTC"), OUT, top_up=True)
    print(H.table(res))
    (OUT / "table.txt").write_text(H.table(res) + "\n")
    print("results:", OUT / "results.json")


if __name__ == "__main__":
    main()
