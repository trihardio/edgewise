"""Crypto round 4, part C: the live crypto strategies, unchanged, on Binance perps grouped by 30-day volume rank.

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md. Trades come from the same engine
code as rounds 3 and 4 (crypto_round3.run_coin), with each strategy's own exits. Dead coins are included.

  .venv/bin/python scripts/research/crypto_round4_ranks.py design strategies/crypto-crash-rebound-v2.yaml ...
  .venv/bin/python scripts/research/crypto_round4_ranks.py holdout FILE.yaml ...     # one look per file content
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp
import crypto_round3 as r3
import crypto_round4 as r4
import crypto_round4_rules as rules

from edgewise.strategies.spec import load_spec

BUCKETS = ((1, 40), (41, 100), (101, 200), (201, 9999))
LOOKS = rules.OUT / "rank_looks.json"


def ranked() -> dict[str, list[str]]:
    """{month: every eligible coin, largest 30-day volume first}. `members` with no real limit, in its own cache file."""
    return perp.members(9999)


def jobs(lo: int, hi: int, hold: bool) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for m, coins in ranked().items():
        if (m >= f"{r4.HOLD:%Y-%m}") == hold and m < f"{perp.END:%Y-%m}":
            for c in coins[lo - 1:hi]:
                out.setdefault(c, []).append(m)
    return out


def summary(x: pd.DataFrame, x2: pd.DataFrame, hold: bool) -> dict[str, Any]:
    if len(x) < 2:
        return {"n": len(x)}
    span = (((perp.END - r4.HOLD) if hold else (r4.HOLD - r3.START)).days) / 365.25
    out = {"n": len(x), "per_year": round(len(x) / span, 1), "coins": int(x["symbol"].nunique()),
           "r": round(float(x["r"].mean()), 3), "r_x2": round(float(x2["r"].mean()), 3),
           "win": round(100 * float((x["pnl"] > 0).mean()), 1)} | rules.extra(x)
    at = pd.DatetimeIndex(x["entry_time"])
    if not hold:
        out["halves"] = [round(float(h.mean()), 3) if len(h) else None for h in (x["r"][at < r3.SPLIT], x["r"][at >= r3.SPLIT])]
    top = x.groupby("symbol")["r"].sum().nlargest(3)
    rest = x[~x["symbol"].isin(top.index)]["r"]
    out["r_without_best_3_coins"] = round(float(rest.mean()), 3) if len(rest) else None
    return out


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] not in ("design", "holdout"):
        raise SystemExit(__doc__)
    hold = sys.argv[1] == "holdout"
    rules.OUT.mkdir(parents=True, exist_ok=True)
    for path in sys.argv[2:]:
        spec, digest = load_spec(path), hashlib.sha1(Path(path).read_text().encode()).hexdigest()[:12]
        looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
        if hold:
            if digest in looks:
                print(f"already looked at this version on {looks[digest]['at']}: {path}")
                continue
            looks[digest] = {"spec": path, "at": datetime.now(UTC).isoformat(timespec="seconds")}
            LOOKS.write_text(json.dumps(looks, indent=1))  # before any result: an empty look is still a look
        print(f"{spec.name} [{spec.timeframe}] {sys.argv[1]}", flush=True)
        res: dict[str, Any] = {}
        for lo, hi in BUCKETS:
            t0, todo = time.time(), jobs(lo, hi, hold)
            with ProcessPoolExecutor(3) as ex:
                args = [(path, c, ms, hold, "swing", ["own"]) for c, ms in sorted(todo.items())]
                parts = [p for p in ex.map(r3.run_coin, args, chunksize=4) if not p.empty]
            t = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame({"x2": np.array([], bool)})
            if len(t):
                assert hold or pd.DatetimeIndex(t["exit_time"]).max() < r4.HOLD  # design never reads a holdout price
            key = f"{lo}-{hi}"
            res[key] = summary(t[~t["x2"]], t[t["x2"]], hold)
            print(f"  rank {key:9s} {json.dumps(res[key])} ({len(todo)} coins, {time.time() - t0:.0f}s)", flush=True)
        with (rules.OUT / "ranks.jsonl").open("a") as f:
            f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), "cmd": sys.argv[1], "spec": path,
                                "digest": digest, "res": res}) + "\n")


if __name__ == "__main__":
    main()
