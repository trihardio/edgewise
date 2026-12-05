"""Re-run versions through the real engine (frozen YAML via spec_io) and report the batch figures (demo account, grade
inputs) for the validation window; also checks the fast simulator trade-for-trade on the same window."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import engine_check as ec, spec_io, search2, versions as V, checks  # noqa: E402

r2 = lib.r2
HEADER = ["Crypto Crash Rebound, round 6 search (rebound family). Frozen from the search; status idea until the holdout look.",
          "Signals on bar CLOSE, fill at NEXT bar's OPEN. Entries are valid in the coin's point-in-time member months only."]


def members_for(uni: str):
    if uni == "perp":
        return {m: sorted(s) for m, s in lib.perp_flags().items()}
    return lib.members(uni)


def spec_path(name: str, v: dict, summary: str = "round 6 rebound version", header=HEADER) -> Path:
    p = lib.OUT / "specs" / f"{name}.yaml"
    p.write_text(spec_io.to_yaml(search2.as_tuples(v), name, summary, header))
    return p


def engine_val(name: str, v: dict, P=None, summary: str = "round 6 rebound version", header=HEADER) -> dict:
    p = spec_path(name, v, summary, header)
    coins = sorted(set((P or V.panel()).sym))
    t = ec.engine_trades(str(p), coins)
    mem = r2.member_mask(t, members_for(v["uni"]))
    et = t["entry_time"]
    oos = t[mem & (et >= lib.VAL_START) & (et < lib.CUT)]
    ref = t[mem & (et < lib.TRAIN_END)]
    res = r2.evaluate(oos, ref, "swing", checks.VAL_YEARS)
    one = oos[~oos["x2"]]
    res["engine_n"], res["engine_r"] = int(len(one)), float(one["r"].mean())
    return res


if __name__ == "__main__":
    from summarize_val import load
    P = V.panel()
    d = load()
    g = d[d.ok].sort_values(["id", "man"])
    out = []
    for _, r in g.iterrows():
        v = json.loads(r.spec)
        if any(c[0] in spec_io.NEEDS_NEW_DSL for c in v["trig"] + v["conf"]):
            out.append({"id": int(r.id), "man": bool(r.man), "needs_new_dsl": True})
            continue
        name = f"rb-c{r.id}{'m' if r.man else 'p'}"
        res = engine_val(name, v, P)
        res.pop("years", None)
        row = {"id": int(r.id), "man": bool(r.man), "sim_n": int(r.n), "sim_r": float(r.r), **{k: res.get(k) for k in ("engine_n", "engine_r", "trades", "exp_r", "pf", "win_pct", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "grade", "score", "coins")}}
        out.append(row)
        print(row, flush=True)
    (lib.OUT / "engine_survivors.json").write_text(json.dumps(out, default=float, indent=1))
