"""Run one pass: python passrun.py <x1|x2> <k>   (candidates in cands/p<k>_<s>.json, already logged in PASSES.md)

A version spec: {"name", "parent", "ver"|"p": parameter overrides on the parent, "cls_ok", "exchange_ok", "tier_ok",
"gates": [...], "hyp"}. Children inherit every field of the parent and override what they name.
Runs every candidate on CHOOSE, picks by the fixed rule (PASSES.md "Fixed method"), runs the pick once on CHECK.
State (the current version and its choose / check scores) lives in state.json; every run appends to versions.csv.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import pandas as pd  # noqa: E402

import core  # noqa: E402
import gates  # noqa: E402,F401  (registers X2 gate functions)
import lib  # noqa: E402
import params  # noqa: E402
import x1  # noqa: E402
import x2  # noqa: E402

OUT = lib.HERE / "out" / "passes"
OUT.mkdir(parents=True, exist_ok=True)
STATE = lib.HERE / "state.json"
VERS = lib.HERE / "versions.csv"
KEYS = ("ret_yr", "dd", "n", "n_yr", "meanR", "win", "be_win", "pf", "taken", "halted", "days", "coins")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def merge(parent: dict, child: dict) -> dict:
    out = json.loads(json.dumps(parent))
    for k, v in child.items():
        if k in ("ver", "p"):
            out.setdefault(k, {}).update(v)
        else:
            out[k] = v
    return out


def rows_for(spec: dict) -> pd.DataFrame:
    r = core.coins()
    if spec.get("cls_ok"):
        r = r[r["cls"].isin(spec["cls_ok"])]
    if spec.get("exchange_ok"):
        r = r[r["exchange"].isin(spec["exchange_ok"])]
    return r


def run_spec(s: str, spec: dict, window: str, k: float = 1.0, controls: int = 0) -> pd.DataFrame:
    rows = rows_for(spec)
    if s == "x1":
        base = params.v0("x1")
        v = x1.Ver(**{**base.__dict__, **spec.get("ver", {}), "name": spec["name"]})
        for kk in ("sides", "regimes", "fast_ok", "weekdays", "tiers"):
            if getattr(v, kk) is not None:
                setattr(v, kk, tuple(getattr(v, kk)))
        t = core.run_x1(v, window, k=k, rows=rows, controls=controls,
                        tier_ok=tuple(spec["tier_ok"]) if spec.get("tier_ok") else None)
    else:
        p = x2.P(**{**params.v0("x2").__dict__, **spec.get("p", {}), "name": spec["name"]})
        g = tuple(spec.get("gates") or ())
        t = core.run_x2(p, window, k=k, rows=rows, controls=controls, gates=g)
    if not t.empty and spec.get("size"):
        t["w"] = gates.SIZERS[spec["size"]](t)
    return t


def score_slice(s: str, t: pd.DataFrame, sl: str) -> dict:
    g = t[t["slice"] == sl] if not t.empty else t
    sc = lib.score(g, s, sl)
    nh = lib.score(g, s, sl, halt=False)
    out = {k: sc.get(k) for k in KEYS}
    out["ret_yr_nohalt"] = nh.get("ret_yr")
    out["dd_nohalt"] = nh.get("dd")
    return out


def qualifies(c: dict, p: dict) -> str | None:
    """'ret' or 'dd' when the candidate meets the choose half of the rule against parent p, else None."""
    if c["n_yr"] < 0.8 * p["n_yr"]:
        return None
    if c["ret_yr"] >= p["ret_yr"] + 0.05 * abs(p["ret_yr"]) and c["dd"] <= p["dd"]:
        return "ret"
    if c["dd"] <= p["dd"] - 5 and c["ret_yr"] >= p["ret_yr"]:
        return "dd"
    return None


def log_version(s: str, spec: dict, sl: str, sc: dict, k: int, note: str) -> None:
    row = {"time": now(), "strategy": s, "pass": k, "version": spec["name"], "parent": spec.get("parent"),
           "slice": sl, **{f"{x}": sc.get(x) for x in KEYS}, "ret_yr_nohalt": sc.get("ret_yr_nohalt"), "note": note,
           "spec": json.dumps({kk: vv for kk, vv in spec.items() if kk != "hyp"}, sort_keys=True)}
    df = pd.DataFrame([row])
    df.to_csv(VERS, mode="a", header=not VERS.exists(), index=False)


def main(s: str, k: int) -> None:
    state = json.loads(STATE.read_text())
    cur = state[s]["current"]
    pc, pk = state[s]["choose"], state[s]["check"]
    cands = json.loads((lib.HERE / "cands" / f"p{k}_{s}.json").read_text())
    assert len(cands) <= 6
    res = []
    for c in cands:
        spec = merge(cur, {kk: vv for kk, vv in c.items()})
        spec["parent"] = cur["name"]
        t = run_spec(s, spec, "choose")
        t.to_parquet(OUT / f"{spec['name']}_choose.parquet")
        sc = score_slice(s, t, "choose")
        q = qualifies(sc, pc)
        log_version(s, spec, "choose", sc, k, f"qualifies={q}")
        res.append((spec, sc, q))
        print(spec["name"], "choose", {x: sc[x] for x in ("ret_yr", "dd", "n_yr", "meanR", "halted")}, "q", q, flush=True)
    ok = [r for r in res if r[2]]
    best = max(ok or res, key=lambda r: r[1]["ret_yr"])
    out = {"pass": k, "strategy": s, "time": now(), "parent": cur["name"], "parent_choose": pc, "parent_check": pk,
           "candidates": [{"name": r[0]["name"], "choose": r[1], "qualifies": r[2]} for r in res],
           "pick": best[0]["name"] if ok else None, "best": best[0]["name"]}
    if ok:
        spec, scc, q = best
        t = run_spec(s, spec, "check")
        t.to_parquet(OUT / f"{spec['name']}_check.parquet")
        sk = score_slice(s, t, "check")
        log_version(s, spec, "check", sk, k, "pick, run once on check")
        same = (sk["ret_yr"] > pk["ret_yr"]) if q == "ret" else (sk["dd"] < pk["dd"])
        trades_ok = sk["n_yr"] >= 0.8 * pk["n_yr"]
        counted = bool(same and trades_ok)
        out.update({"pick_check": sk, "qualified_on": q, "check_same_way": bool(same), "check_trades_ok": bool(trades_ok),
                    "counted": counted})
        if counted:
            state[s]["current"] = spec
            state[s]["choose"], state[s]["check"] = scc, sk
    else:
        out["counted"] = False
    state[s].setdefault("history", []).append({"pass": k, "counted": out["counted"], "version": state[s]["current"]["name"]})
    STATE.write_text(json.dumps(state, indent=1))
    (OUT / f"p{k}_{s}.json").write_text(json.dumps(out, indent=1, default=str))
    print("PASS", k, s, "pick", out.get("pick"), "counted", out["counted"],
          "check", {x: out.get("pick_check", {}).get(x) for x in ("ret_yr", "dd", "n_yr", "meanR")})


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
