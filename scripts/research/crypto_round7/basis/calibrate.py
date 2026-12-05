"""Basis search: the fast simulator against the real engine, trade by trade. For a few versions (long and short, every
exit kind used: ATR stop, 2R/3R/no target, trail, partial + break-even, the premium exit rule, time stop) every coin's
trades come from `crypto_round2.run_coin` (batch.stock_spec + engine.run, the app's costs) and from sim.one +
sim.sequence on the panel. Entry and exit times must match and R must agree to 1e-9.

  .venv/bin/python -I scripts/research/crypto_round7/basis/calibrate.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402  (hooks + holdout guard first)
import sim  # noqa: E402
import versions as V  # noqa: E402

CAL = lib.OUT / "calibrate"
CAL.mkdir(exist_ok=True)
VS = [
    {"side": "L", "conds": [["zb90", "<", -1.5], ["roc7", "<", -5.0]], "x": {"m": 1.5, "tg": "rr2", "ts": 14, "mg": "plain", "xr": 0}},
    {"side": "L", "conds": [["rb180", "<", 10.0]], "x": {"m": 2.5, "tg": "trail", "ts": 30, "mg": "pb", "xr": 1}},
    {"side": "S", "conds": [["zb90", ">", 1.5], ["roc7", ">", 10.0]], "x": {"m": 1.5, "tg": "rr3", "ts": 7, "mg": "pb", "xr": 0}},
    {"side": "S", "conds": [["bas1", ">", 0.03], ["b_up50", "==", 0]], "x": {"m": 2.5, "tg": "none", "ts": 30, "mg": "plain", "xr": 1}},
]


def _engine(a):
    path, sym = a
    return lib.r2.run_coin((path, "swing", sym, "2017-01-01", "2024-07-01"))


def main() -> None:
    P = sim.Panel()
    worst = 0.0
    for n, v in enumerate(VS):
        d = 1 if v["side"] == "L" else -1
        path = CAL / f"v{n}.yaml"
        path.write_text(V.to_yaml(v, f"calibrate {n}"))
        sig = np.flatnonzero(V.entry_mask(P, v))
        R, XK = sim.build_map(P, v["x"], d, rows=sig)
        tk = sim.sequence(sig, R, XK)
        fast = pd.DataFrame({"symbol": P.sym[tk], "entry_time": P.t[tk + 1], "exit_time": P.t[XK[tk]], "r": R[tk]})
        syms = sorted(set(fast["symbol"]))
        with mp.get_context("fork").Pool(4) as pool:
            eng = pd.concat([t for t in pool.map(_engine, [(str(path), s) for s in syms]) if len(t)], ignore_index=True)
        eng = eng[~eng["x2"]]
        # the engine sees bars from each listing's start; the panel's premium starts later, so compare where both can trade
        eng = eng[eng["entry_time"] >= fast["entry_time"].min()]
        m = fast.merge(eng[["symbol", "entry_time", "exit_time", "r"]], on=["symbol", "entry_time"], how="outer",
                       suffixes=("_f", "_e"), indicator=True)
        both = m[m["_merge"] == "both"]
        dr = float((both["r_f"] - both["r_e"]).abs().max()) if len(both) else float("nan")
        dx = int((both["exit_time_f"] != both["exit_time_e"]).sum())
        worst = max(worst, dr if dr == dr else 0)
        print(f"v{n} {v['side']} {sim.xid(v['x'])}: fast {len(fast)}, engine {len(eng)}, matched {len(both)}, "
              f"only fast {int((m['_merge'] == 'left_only').sum())}, only engine {int((m['_merge'] == 'right_only').sum())}, "
              f"exit-time diffs {dx}, max |dR| {dr:.2e}", flush=True)
        m[m["_merge"] != "both"].head(10).to_csv(CAL / f"v{n}_unmatched.csv")
    lib.log({"check": "calibrate", "max_dr": worst}, "calibrate.jsonl")


if __name__ == "__main__":
    main()
