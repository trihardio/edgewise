"""Runs one refinement pass for one strategy (PHASE2.md steps 3-4 and the pass rule; PASSES.md 'Fixed method').

    .venv/bin/python passrun.py S1 1      reads cands/S1_p1.json  {name: {"delta": {...}, "flag": "..."}}
Candidates are scored on CHOOSE only; only the pick is scored on CHECK. Appends every version to versions.csv, the pass
result to PASSES.md, and keeps the current version per strategy in state.json. Never simulates validation.
"""

from __future__ import annotations

import copy
import csv
import datetime as dt
import json
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
import base as B  # noqa: E402
import orb2  # noqa: E402
import s1  # noqa: E402

RUN = {"S1": s1.run, "S2": orb2.run}
STATE = B.HERE / "state.json"
VCSV = B.HERE / "versions.csv"
FIELDS = ["strategy", "version", "pass", "role", "params", "flag", "slice", "n", "n_yr", "ret_yr", "dd", "mean_r",
          "mean_rw", "pf", "win", "be_win", "days", "ret_yr_1pct", "dd_1pct", "halted_1pct", "counted", "note"]


def merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in b.items():
        out[k] = merge(out.get(k) or {}, v) if isinstance(v, dict) else v
    return out


def row(strat, ver, k, role, params, flag, sl, tr, counted="", note=""):
    s = B.score(tr, sl)
    s1p = B.score(tr, sl, risk=1.0)
    r = dict(strategy=strat, version=ver, **{"pass": k}, role=role, params=json.dumps(params, sort_keys=True),
             flag=flag, slice=sl, counted=counted, note=note, ret_yr_1pct=s1p["ret_yr"], dd_1pct=s1p["dd"],
             halted_1pct=s1p["halted"], **{f: s[f] for f in ("n", "n_yr", "ret_yr", "dd", "mean_r", "mean_rw", "pf",
                                                              "win", "be_win", "days")})
    new = not VCSV.exists()
    with open(VCSV, "a", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if new:
            w.writeheader()
        w.writerow(r)
    return s


def main(strat: str, k: int):
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    cur = state.get(strat, {"version": "v0", "params": {}, "flag": ""})
    cands = json.loads((B.HERE / "cands" / f"{strat}_p{k}.json").read_text())
    base_tr = RUN[strat](cur["params"])
    prev_c = row(strat, cur["version"], k, "previous", cur["params"], cur.get("flag", ""), "choose", base_tr)
    res, trs = {}, {}
    for name, c in cands.items():
        params = merge(cur["params"], c["delta"])
        tr = RUN[strat](params)
        trs[name] = (params, tr)
        res[name] = row(strat, name, k, "candidate", params, c.get("flag", ""), "choose", tr)
        res[name]["ok"] = B.counts(prev_c, res[name])
    elig = [n for n, s in res.items() if (s["ok"]["ret_up"] or s["ok"]["dd_down"]) and s["ok"]["trades_ok"]]
    pick = max(elig or res, key=lambda n: res[n]["ret_yr"])
    params, tr = trs[pick]
    prev_k = row(strat, cur["version"], k, "previous", cur["params"], cur.get("flag", ""), "check", base_tr)
    pk = row(strat, pick, k, "pick", params, cands[pick].get("flag", ""), "check", tr)
    ok_k = B.counts(prev_k, pk)
    if pick in elig:
        way = "ret_up" if res[pick]["ok"]["ret_up"] else "dd_down"
        same = (pk["ret_yr"] > prev_k["ret_yr"]) if way == "ret_up" else (pk["dd"] < prev_k["dd"])
        counted = same and ok_k["trades_ok"]
    else:
        way, counted = "none", False
    newv = f"v{k}"
    flag = "; ".join(x for x in (cur.get("flag", ""), cands[pick].get("flag", "")) if x) if counted \
        else cur.get("flag", "")
    state[strat] = {"version": newv, "params": params if counted else cur["params"], "flag": flag,
                    "from": pick if counted else cur["version"]}
    STATE.write_text(json.dumps(state, indent=1))
    (tr if counted else base_tr).to_parquet(B.OUT / f"{strat}_{newv}_design.parquet")
    out = dict(prev_choose=prev_c, prev_check=prev_k, cands=res, pick=pick, pick_check=pk, way=way,
               counted=bool(counted), new_version=newv)
    (B.OUT / f"pass_{strat}_{k}.json").write_text(json.dumps(out, indent=1, default=str))
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    f = lambda s: f"{s['ret_yr']:+.2f}%/yr, dd {s['dd']:.2f}%, {s['n_yr']:.0f}/yr, {s['mean_rw']:+.3f}R(w)"  # noqa
    lines = [f"\n### {strat} pass {k} result ({ts}, appended after the run)",
             f"- previous {cur['version']}: choose {f(prev_c)}; check {f(prev_k)}"]
    for n, s in res.items():
        lines.append(f"- {n}: choose {f(s)}; meets choose half: "
                     f"{'yes' if n in elig else 'no'} {s['ok']}{' [' + cands[n]['flag'] + ']' if cands[n].get('flag') else ''}")
    lines.append(f"- pick {pick}: check {f(pk)} (figure {way}); "
                 f"**{'counted -> ' + newv + ' = ' + pick if counted else f'pass {k}: no change found, {newv} = ' + cur['version']}**")
    with open(B.HERE / "PASSES.md", "a") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], int(sys.argv[2]))
