"""Basis search, stage 2: the training survivors on VALIDATION (entries 2022-08-01 .. 2024-06-30), fast path.
Sequencing runs over every signal of the whole cut panel (engine-equivalent), then trades are kept by universe
membership and window. Stats: n, mean R, win rate, t by entry day, fast z_any / z_same, per-year mean R (2022 Aug-Dec,
2023, 2024 H1), mean R with each taken trade re-simulated at 2x costs. Output OUT/val_log.csv.gz (every survivor).
A version passes the fast validation bar when t >= 2.5, z_any and z_same >= 1.645, each year has trades and a positive
mean R, and 2x-cost R > 0. Validation never builds anything: it only picks among training survivors.

  .venv/bin/python -I scripts/research/crypto_round7/basis/validate.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import search as S  # noqa: E402
import sim  # noqa: E402

_P: sim.Panel | None = None
_E: dict[int, dict] = {}
XS = {sim.xid(x): x for x in sim.exit_space()}


def x2_r(P: sim.Panel, v: dict, tk: np.ndarray) -> float:
    d = 1 if v["side"] == "L" else -1
    x = v["x"]
    target, man = sim.cfg_parts(x)
    xr = sim.exit_rule(P, d, x["xr"])
    xr = None if xr is None else xr.tolist()
    rs = [sim.one(P, int(j), d, x["m"] * P.atr[j], xr, x["ts"], man, target, 2.0)[0] for j in tk]
    return float(np.mean(rs)) if rs else float("nan")


def run_group(a: tuple) -> list[dict]:
    (xid, side), items = a
    P = _P
    x = XS[xid]
    d = 1 if side == "L" else -1
    R, XK = sim.load_map(x, d)
    cx = S.Ctx(P, R, "val")
    out = []
    for eid, uni in items:
        e = _E[eid]
        m, mk = P.can.copy(), np.ones(P.n, bool)
        for c in e["conds"]:
            cm = S._mask(P, c)
            m &= cm
            if c[0].startswith("b_"):
                mk &= cm
        tk = sim.sequence(np.flatnonzero(m), R, XK)
        s = S.stats(cx, tk, uni, mk, (2022, 2023, 2024))
        tv = tk[cx.elig[uni][tk]]
        s["r_x2"] = x2_r(P, {"side": side, "x": x}, tv) if len(tv) else float("nan")
        out.append({"eid": eid, "xid": xid, "uni": uni, **{f"v_{k}": val for k, val in s.items()}})
    return out


def passes_val(s: dict) -> bool:
    yrs = all(s.get(f"v_n{y}", 0) > 0 and s.get(f"v_r{y}", -1) > 0 for y in (2022, 2023, 2024))
    return (s.get("v_t", 0) >= 2.5 and s.get("v_z_any", 0) >= 1.645 and s.get("v_z_same", 0) >= 1.645 and yrs
            and s.get("v_r_x2", -1) > 0)


def main() -> None:
    global _P, _E
    _P = sim.Panel()
    _E = {e["eid"]: e for e in S.entries()}
    tl = pd.read_csv(lib.OUT / "train_log.csv.gz")
    sv = tl[tl["pass_train"]]
    for _, r in sv.head(50).iterrows():      # the log's entry text must be the entry the search ran
        assert repr(_E[int(r["eid"])]["conds"]) == r["conds"]
    groups: dict[tuple, list] = {}
    for r in sv.itertuples():
        groups.setdefault((r.xid, r.side), []).append((int(r.eid), r.uni))
    print(f"{len(sv)} training survivors in {len(groups)} exit maps", flush=True)
    t0 = time.time()
    with mp.get_context("fork").Pool(4) as pool:
        rows = [x for part in pool.map(run_group, list(groups.items()), chunksize=1) for x in part]
    vl = sv.merge(pd.DataFrame(rows), on=["eid", "xid", "uni"], how="left")
    vl["pass_val"] = [passes_val(r) for r in vl.to_dict("records")]
    vl.to_csv(lib.OUT / "val_log.csv.gz", index=False)
    print(f"{len(vl)} validated, {int(vl['pass_val'].sum())} pass the fast bar, {time.time() - t0:.0f}s", flush=True)
    lib.log({"step": "validate", "survivors": len(vl), "pass": int(vl["pass_val"].sum()), "sec": round(time.time() - t0)},
            "steps.jsonl")


if __name__ == "__main__":
    main()
