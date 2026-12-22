"""v0 of each strategy, and the version table (every version ever run is added here and to versions.csv)."""
from __future__ import annotations

import json

import lib
import x1
import x2


def v0(s: str):
    if s == "x1":
        p = json.loads((lib.ROOT / "scripts/research/round16/w2_crypto/params/F1_V01.json").read_text())
        keep = {k: p[k] for k in ("interval", "trail", "entry", "A", "L", "look", "target_r", "cost_gate", "be",
                                  "no_entry_last")}
        keep["sides"] = tuple(p["sides"])
        return x1.Ver(name="X1-v0", **keep)
    return x2.P(name="X2-v0")
