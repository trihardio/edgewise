"""Pre-registration: writes OUT/cells.json (every version of P1-P3, the exit grid and the training bar) BEFORE any
return is computed. Thresholds were set from training-window quantiles of the flow readings at the event bar (dist.py,
no returns) and rounded. Run once; a second run refuses to overwrite.

Training bar (fixed here): at least 30 training trades, mean R > 0 and t by entry day >= 2.0 at 1x costs, mean R > 0
at 2x costs, and a mean R at least 0.05R above the plain twin's training mean R. Survivors go to checks.py.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

STOPS = {"atr4": ["atr", 4.0], "sw1": ["swing", 1.0]}   # 4 x ATR(14) | beyond the 24-bar extreme by 1 x ATR(14)
TARGETS = ["rr2", "rr3", "trail"]                         # trail = no fixed target, 3 x ATR(14) behind the best price after +1R
TSTOPS = [24, 72]
MGMT = {"plain": {}, "pbe": {"parts": [[1.0, 0.5]], "be": 1.0}, "slp": {"be": 1.0, "locks": [[2.0, 1.0]]}}


def exits() -> list[dict]:
    out = []
    for (sid, stop), tg, ts, (mid, mg) in itertools.product(STOPS.items(), TARGETS, TSTOPS, MGMT.items()):
        x = {"id": f"{sid}-{tg}-t{ts}-{mid}", "ts": ts, "tg": "none" if tg == "trail" else tg,
             "parts": mg.get("parts", []), "be": mg.get("be"), "locks": mg.get("locks", []),
             "trail": [3.0, 1.0] if tg == "trail" else None}
        out.append({"stop": stop, "x": x})
    return out


GRIDS = {
    # P1 short: whales cut (W falls), retail adds (A rises), OI grows, over the look-back L ending at the decision
    "P1": {"side": "S", "kinds": ["PUMP24", "SPIKE1"],
           "grid": {"dW": None, "dA": None, "dOI": None, "L": [4, 24], "wait": [0, 6]}},
    # P2 long: whales led: W and OI rose over L hours ending at the START bar's open (price was quiet then)
    "P2": {"side": "L", "kinds": ["START"], "grid": {"lW": None, "lOI": None, "L": [12, 24], "wait": [0]}},
    # P3 long: OI flushed over L during the dump, last 8 h funding negative
    "P3": {"side": "L", "kinds": ["DROP1", "DROP4"], "grid": {"dOI": None, "fund": None, "L": [4, 24], "wait": [0, 12]}},
}


def conditions(idea: str, g: dict) -> list[dict]:
    out = []
    if idea == "P1":
        for L, w, a, b, c in itertools.product(g["L"], g["wait"], g["dW"], g["dA"], g["dOI"]):
            out.append({"conds": [[f"dW{L}", "<=", a], [f"dA{L}", ">=", b], [f"dOI{L}", ">=", c]], "wait": w})
    elif idea == "P2":
        for L, a, c in itertools.product(g["L"], g["lW"], g["lOI"]):
            out.append({"conds": [[f"lW{L}", ">=", a], [f"lOI{L}", ">=", c]], "wait": 0})
    else:
        for L, w, c, f in itertools.product(g["L"], g["wait"], g["dOI"], g["fund"]):
            out.append({"conds": [[f"dOI{L}", "<=", c], ["fund", "<=", f]], "wait": w})
    return out


def main(thr: dict) -> None:
    f = lib.OUT / "cells.json"
    assert not f.exists(), "cells.json is frozen"
    ideas = {}
    for idea, spec in GRIDS.items():
        g = {**spec["grid"], **thr[idea]}
        assert all(v is not None for v in g.values())
        ideas[idea] = {"side": spec["side"], "kinds": spec["kinds"], "grid": g, "conditions": conditions(idea, g)}
    cells = {"frozen_at": datetime.now(UTC).isoformat(timespec="seconds"),
             "training_bar": {"min_n": 30, "min_r": 0.0, "min_t": 2.0, "beat_twin_by": 0.05},
             "exits": exits(), "ideas": ideas}
    n = sum(len(i["conditions"]) * len(i["kinds"]) for i in ideas.values()) * len(cells["exits"])
    cells["n_flow_versions"] = n
    txt = json.dumps(cells, indent=1)
    f.write_text(txt)
    print("frozen", cells["frozen_at"], "flow versions", n, "sha256", hashlib.sha256(txt.encode()).hexdigest()[:16])


if __name__ == "__main__":
    main(json.loads(sys.argv[1]))
