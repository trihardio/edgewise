"""Listing search, stage 2: pick training survivors (fixed rule) and validate them.

Training survivor rule (fixed before any validation number was seen):
  n >= 40 trades, >= 25 coins, avg R >= 0.10 at 1x, avg R > 0 at 2x costs, avg R > 0 with real funding, t by entry day >= 2.0,
  every training year with >= 5 trades positive (and at least 2 such years). Identical results (same n, avg R, win) are one
  version. Ranked by t, the top TOP go to validation.
Validation then runs the cheap checks (t >= 2.5, each validation year positive with >= 3 trades, 2x costs and real funding
positive), then the robustness checks (all one-step neighbours positive, without best 3 coins / best 3 months positive),
then the two random checks (>= 95% on both). Every step is logged.

  .venv/bin/python -I scripts/research/crypto_round7/listing/stage2.py <glob of search1 logs> <top> [workers]
"""
from __future__ import annotations

import glob
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import pandas as pd  # noqa: E402
import sim  # noqa: E402
import val  # noqa: E402

_P = None


def _init():
    global _P
    _P = sim.Panel()


def survivors(files: list[str], top: int) -> list[dict]:
    rows = []
    for f in files:
        rows += [json.loads(x) for x in open(f)]
    D = pd.DataFrame(rows)
    D = D[D["n"].fillna(0) >= 40]
    D = D[(D.coins >= 25) & (D.avg_r >= 0.10) & (D.r2x > 0) & (D.r_fund > 0) & (D.t >= 2.0)]

    def years_ok(by):
        v = list(by.values())
        return len(v) >= 2 and all(x > 0 for x in v)
    D = D[D.by_year.map(years_ok)]
    D = D.drop_duplicates(["n", "avg_r", "win"]).sort_values("t", ascending=False).head(top)
    return D.to_dict("records")


def work(item: dict) -> dict:
    v = item["v"]
    out = {"id": item["id"], "v": v, "train": {k: item.get(k) for k in ("n", "avg_r", "win", "t", "r2x", "r_fund")}}
    s = val.summary(_P, v)
    out["val"] = s
    cheap = s.get("n", 0) >= 30 and s["avg_r"] > 0 and s["t"] >= 2.5 and s["years_ok"] and s["r2x"] > 0 and s["r_fund"] > 0
    out["cheap"] = bool(cheap)
    if not cheap:
        return out
    out["nb"] = val.neighbor_check(_P, v)
    out["wo"] = val.without_best(_P, val.run(_P, v))
    out["robust"] = bool(out["nb"]["nb_ok"] and all(x > 0 for x in out["wo"].values()))
    if out["robust"]:
        out["rand"] = val.random_checks(_P, v, 200, seed=1)
        out["pass"] = bool(out["rand"]["any_pct"] >= 95 and out["rand"]["same_pct"] >= 95)
    return out


if __name__ == "__main__":
    files = sorted(glob.glob(str(lib.OUT / sys.argv[1])))
    top = int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    items = survivors(files, top)
    tag = sys.argv[4] if len(sys.argv) > 4 else "val"
    print(len(items), "training survivors from", len(files), "files", flush=True)
    with ProcessPoolExecutor(workers, initializer=_init) as ex, open(lib.OUT / f"{tag}_stage.jsonl", "w") as fh:
        for r in ex.map(work, items, chunksize=2):
            fh.write(json.dumps(r, default=str) + "\n")
            fh.flush()
    print("done")
