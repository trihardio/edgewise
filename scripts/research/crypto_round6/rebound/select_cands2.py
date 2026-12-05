"""Parsimony round: pick <= 60 diverse plain bases (DSL-only features, at most 3 confluences, none repeating a trigger rule) from the stage-2 plateau pool (training numbers only), sweep 12 exit.manage configs on
TRAINING for each, and write cands2.json (base + plain + best managed config by training 2x-cost R)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import search1, search2, versions as V  # noqa: E402

MAN = {
    "v2_partial_lock": {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3.0, "to_r": 1.5}]},
    "be_0.5": {"breakeven_at_r": 0.5}, "be_1.0": {"breakeven_at_r": 1.0},
    "be0.5_part1_50": {"breakeven_at_r": 0.5, "partials": [{"at_r": 1.0, "pct": 50}]},
    "part1_50_lock1_0": {"partials": [{"at_r": 1.0, "pct": 50}], "lock": [{"at_r": 1.0, "to_r": 0.0}]},
    "early_rsi65": {"take_early": {"rule": ("rsi14", ">", 65.0), "min_r": 1.0}},
    "early_rsi70_.5": {"take_early": {"rule": ("rsi14", ">", 70.0), "min_r": 0.5}},
    "trail3_after1.5": {"trail": {"length": 14, "mult": 3.0, "after_r": 1.5}},
    "trail2_after1": {"trail": {"length": 14, "mult": 2.0, "after_r": 1.0}},
    "lock1_0": {"lock": [{"at_r": 1.0, "to_r": 0.0}]},
    "part.5_30_be.5": {"partials": [{"at_r": 0.5, "pct": 30}], "breakeven_at_r": 0.5},
}


def simple(spec: str) -> bool:
    v = json.loads(spec)
    feats = [c[0] for c in v["trig"] + v["conf"]]
    if any(f.startswith("br_") for f in feats):
        return False
    if len(v["conf"]) > 3:
        return False
    tr = {tuple(c[:2]) for c in v["trig"]}
    return not any(tuple(c[:2]) in tr for c in v["conf"]) and (not v["conf"] or v["min"] >= (len(v["conf"]) + 1) // 2)


def key_feats(v):
    return (v["fam"], v["uni"], frozenset(c[0] for c in v["trig"]), frozenset(c[0] for c in v["conf"]))


if __name__ == "__main__":
    P = V.panel()
    g = pd.read_pickle(lib.OUT / "cand_pool.pkl")
    g = g[g["spec"].map(simple)]
    chosen, seen, per_fam, per_uni = [], set(), {}, {}
    for spec in g["spec"]:   # already sorted by S desc
        v = json.loads(spec)
        k = key_feats(v)
        if k in seen or per_fam.get(v["fam"], 0) >= 12 or per_uni.get(v["uni"], 0) >= 16:
            continue
        seen.add(k); chosen.append(v)
        per_fam[v["fam"]] = per_fam.get(v["fam"], 0) + 1; per_uni[v["uni"]] = per_uni.get(v["uni"], 0) + 1
        if len(chosen) == 60:
            break
    out = []
    for n, v in enumerate(chosen):
        vt = search2.as_tuples(v)
        plain = search1.train_stats(P, vt)
        best = None
        sweep = {}
        for name, man in MAN.items():
            w = dict(vt, man=man)
            st = search1.train_stats(P, w)
            sweep[name] = {k: st.get(k) for k in ("n", "r", "r_x2", "win", "t", "t_ev")}
            if st.get("r_x2") is not None and (best is None or st["r_x2"] > sweep[best]["r_x2"]):
                best = name
        out.append({"id": 100 + n, "base": v, "plain_train": plain, "sweep": sweep, "best_man": best, "man": MAN[best] if best else None})
    # tuples -> lists for JSON
    (lib.OUT / "cands2.json").write_text(json.dumps(out, indent=1, default=list))
    print(len(out), per_fam, per_uni)
