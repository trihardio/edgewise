"""Basis search, stage 3 driver: full protocol checks (checks.full: 200-draw random checks, t by entry day, years,
one step away, without best 3 coins / months, 2x costs) on every version that passed the fast validation bar, in
order of TRAINING t. Results: OUT/full_checks.jsonl (every checked version) and a short table on stdout.
Finalist eligibility on top of the checks: family P, T or G (not the T0 / FR references), target 2R or more or no
target with the trailing stop (D-109/D-110).

  .venv/bin/python -I scripts/research/crypto_round7/basis/finalize.py [max_versions]
"""

from __future__ import annotations

import ast
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as CK  # noqa: E402
import lib  # noqa: E402
import sim  # noqa: E402

XS = {sim.xid(x): x for x in sim.exit_space()}
_P: sim.Panel | None = None


def version(r: dict) -> dict:
    return {"side": r["side"], "fam": r["fam"], "conds": ast.literal_eval(r["conds"]), "x": XS[r["xid"]],
            "uni": r["uni"], "eid": int(r["eid"]), "xid": r["xid"]}


def eligible(v: dict) -> bool:
    return v["fam"] in ("P", "T", "G") and v["x"]["tg"] in ("rr2", "rr3", "trail")


def _check(v: dict) -> dict:
    c = CK.full(_P, v)
    return {"v": v, **c, "verdict": CK.verdict(c), "eligible": eligible(v)}


def main() -> None:
    global _P
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    _P = sim.Panel()
    vl = pd.read_csv(lib.OUT / "val_log.csv.gz")
    cand = vl[vl["pass_val"]].sort_values("t", ascending=False).head(cap)
    vs = [version(r) for r in cand.to_dict("records")]
    print(f"{int(vl['pass_val'].sum())} pass the fast bar; checking {len(vs)}", flush=True)
    t0 = time.time()
    with mp.get_context("fork").Pool(4) as pool:
        res = pool.map(_check, vs, chunksize=1)
    with open(lib.OUT / "full_checks.jsonl", "w") as fh:
        for r in res:
            fh.write(json.dumps(r, default=str) + "\n")
    rows = []
    for r in res:
        v, val = r["v"], r["val"]
        rows.append({"fam": v["fam"], "side": v["side"], "uni": v["uni"], "conds": v["conds"], "xid": v["xid"],
                     "n": val.get("n"), "r": val.get("r"), "t": val.get("t"), "any": r["random"].get("any_day"),
                     "same": r["random"].get("same_day"), "pass": r["verdict"]["pass"], "elig": r["eligible"],
                     "failed": ",".join(r["verdict"]["failed"])})
    tab = pd.DataFrame(rows)
    tab.to_csv(lib.OUT / "full_checks.csv", index=False)
    print(f"{len(tab)} checked, {int(tab['pass'].sum())} pass every check, "
          f"{int((tab['pass'] & tab['elig']).sum())} eligible finalists, {time.time() - t0:.0f}s", flush=True)
    lib.log({"step": "finalize", "checked": len(tab), "pass": int(tab["pass"].sum()),
             "eligible": int((tab["pass"] & tab["elig"]).sum())}, "steps.jsonl")


if __name__ == "__main__":
    main()
