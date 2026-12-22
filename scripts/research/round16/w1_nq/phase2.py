"""Phase 2 entry point: every W1 candidate as one function over a 1m bar DataFrame.

    run(params, bars_1m, start, end) -> trades DataFrame (one row per order; filled rows carry entry, stop, target,
                                        exit, r, r_gross, cost_r)

params (saved per candidate in phase2_params.json):
  version       I1g3 (finalist, F-IM) | O1g4 (F-ORB) | S3 (F-SB-S) | P1g3 (F-SB-P, Powell) | M3 (F-MIM)
  session_open  "HH:MM" New York clock of the session the rule times itself on (research: "09:30"); every rule time
                (10:00, 11:00, 14:00, 15:30, 16:00, 18:00, the 03:00 / 14:00 windows) moves with it
  tick          price tick used by fills (limit through-by-a-tick, stop buffers)
  cost_side     cost of one fill in price units, or cost_frac: cost of one fill as a fraction of price
  roll_weeks    true for CME index futures (drop expiry weeks, back-adjust the regime closes), false otherwise
bars_1m: UTC DatetimeIndex; columns open, high, low, close, volume. start / end: session dates [start, end); bars
before start are the warm-up (F-IM 15 sessions; ORB, MIM, SB 15 sessions for ADR14 / A30; the regime label 201).
No symbol or path is hard-coded. One instrument a call.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

import common as C
import fams as F
import im_rule
import r2  # noqa: F401  (registers the R2 versions)
import versions as V

KEY = "X"  # the injected instrument


def run(params: dict, bars_1m: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    p = dict(params)
    ver = p["version"]
    hh, mm = map(int, p.get("session_open", "09:30").split(":"))
    cost = ((lambda px: p["cost_frac"] * px) if p.get("cost_frac") is not None
            else (lambda px, c=p.get("cost_side", 0.3625): c))
    if ver == "I1g3":
        q = dict(session_open=p.get("session_open", "09:30"), cost_side=p.get("cost_side", 0.3625),
                 cost_frac=p.get("cost_frac"),
                 skip_dates=im_rule.cme_expiry_weeks() if p.get("roll_weeks", False) else None)
        return im_rule.run(q, bars_1m, start, end)
    # shortcut: module globals are swapped for the call (one instrument at a time, not thread-safe); upgrade to an
    # explicit context object if phase 2 runs several instruments in one process concurrently.
    saved = (C.bars, C.SHIFT, C.ROLL_ON, C.TICK, F.TICK, dict(C.COST_OVERRIDE))
    try:
        C.bars = lambda inst: bars_1m if inst == KEY else saved[0](inst)
        C.SHIFT = hh * 60 + mm - 570
        C.ROLL_ON = bool(p.get("roll_weeks", False))
        C.TICK = F.TICK = float(p.get("tick", 0.25))
        C.COST_OVERRIDE[KEY] = cost
        C.grid.cache_clear()
        fam, _insts, build, manage = V.VERSIONS[ver]
        lo = pd.Timestamp(start).date() if start is not None else dt.date.min
        hi = pd.Timestamp(end).date() if end is not None else dt.date.max

        def f(inst, d):
            return lo <= C.grid(inst)["days"][d] < hi
        tr = C.run(KEY, build(KEY, f), manage=manage)
        if len(tr):
            tr = V.ensure_cols(tr)
        return tr
    finally:
        C.bars, C.SHIFT, C.ROLL_ON, C.TICK, F.TICK = saved[:5]
        C.COST_OVERRIDE.clear()
        C.COST_OVERRIDE.update(saved[5])
        C.grid.cache_clear()


PARAMS = {
    "I1g3": dict(version="I1g3", session_open="09:30", cost_side=0.3625, roll_weeks=True),
    "O1g4": dict(version="O1g4", session_open="09:30", tick=0.25, cost_side=0.3625, roll_weeks=True),
    "S3": dict(version="S3", session_open="09:30", tick=0.25, cost_side=0.3625, roll_weeks=True),
    "P1g3": dict(version="P1g3", session_open="09:30", tick=0.25, cost_side=0.3625, roll_weeks=True),
    "M3": dict(version="M3", session_open="09:30", tick=0.25, cost_side=0.3625, roll_weeks=True),
}

if __name__ == "__main__":
    import json
    import warnings
    warnings.filterwarnings("ignore")
    (C.HERE / "phase2_params.json").write_text(json.dumps(PARAMS, indent=1))
    # self-check: on NQ design data the adapter reproduces the research trade lists exactly
    out = {}
    for v in ("O1g4", "S3", "P1g3", "M3"):
        tag = "r2" if v in r2.R2 else "r1"
        ref = pd.read_parquet(C.HERE / "out" / tag / f"{v}_design.parquet")
        ref = ref[(ref.inst == "NQ") & ref.filled].sort_values("entry_t").reset_index(drop=True)
        got = run(PARAMS[v], C.bars("NQ"), "2017-01-01", "2023-01-01")
        got = got[got.filled].sort_values("entry_t").reset_index(drop=True)
        same = len(got) == len(ref) and np.allclose(got.r.to_numpy(float), ref.r.to_numpy(float))
        out[v] = dict(n_adapter=len(got), n_research=len(ref), identical_r=bool(same))
    print(json.dumps(out))
