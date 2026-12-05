"""Validation and finalist checks for training survivors.

  .venv/bin/python -I scripts/research/crypto_round6/ict/finalist.py cheap --ids ID1 ID2 ...    (validation summary, 1x and 2x)
  .venv/bin/python -I scripts/research/crypto_round6/ict/finalist.py full --ids ID                (adds random draws, neighbours, demo)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import search as S  # noqa: E402
import select_train as ST  # noqa: E402
import validate as VA  # noqa: E402

RES = core.OUT / "validation.jsonl"


def find(ids: list[str]) -> dict[str, dict]:
    want = set(ids)
    out = {}
    for r in ST.load_all():
        if r["id"] in want:
            out[r["id"]] = r["v"]
    return out


def gates(s: dict) -> dict:
    """The finalist's validation gates that need only the validation trades."""
    if not s.get("n"):
        return {"all": False}
    g = {"n>=100": s["n"] >= 100, "mean_r>0": s["mean_r"] > 0, "t_day>=2.5": s["t_day"] >= 2.5, "t_cluster>=2.5": s["t_cl"] >= 2.5,
         "each_year>0": all(m > 0 for _, m in s["yr"].values()), "2x>0": (s["mean_r_2x"] or -1) > 0,
         "no_best3_coins>0": (s["no_best3_coins"] or -1) > 0, "no_best3_months>0": (s["no_best3_months"] or -1) > 0}
    g["all"] = all(g.values())
    return g


def demo(v: dict, universe, t1: pd.DataFrame, t2: pd.DataFrame, train: pd.DataFrame) -> dict:
    import crypto_round2 as r2  # noqa: PLC0415 - heavy import, finalists only
    tt = pd.concat([t1.assign(x2=False), t2.assign(x2=True)], ignore_index=True)
    ev = r2.evaluate(tt, train.assign(x2=False), "intraday", years_span=(VA.VHI - VA.VLO).days / 365.25)
    keep = ("trades", "exp_r", "pf", "win_pct", "dd_1pct", "per_year", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped",
            "grade", "score", "reasons", "coins", "gates")
    return {k: ev.get(k) for k in keep}


def cmd_cheap(a) -> None:
    vs = find(a.ids)
    with RES.open("a") as fh:
        for i, v in vs.items():
            u = D.universe(v.get("u", "top10"))
            s = VA.quick(v, u)
            g = gates(s)
            fh.write(json.dumps({"id": i, "stage": "cheap", "v": v, "s": s, "g": g}) + "\n")
            print(i, v["tf"], v["fam"], v["side"], {k: s.get(k) for k in ("n", "days", "per_year", "win", "be_win", "mean_r", "mean_r_2x", "t_day", "t_cl")},
                  "years", s.get("yr"), "gates_fail", [k for k, x in g.items() if not x and k != "all"], flush=True)


def cmd_full(a) -> None:
    vs = find(a.ids)
    train_t = None
    for i, v in vs.items():
        u = D.universe(v.get("u", "top10"))
        t1, t2 = VA.val_trades(v, u), VA.val_trades(v, u, True)
        s = VA.summarize(t1, t2)
        g = gates(s)
        rec = {"id": i, "stage": "full", "v": v, "s": s, "g": g}
        rc = VA.random_checks(v, u, t1.assign(x2=False), draws=a.draws)
        rec["random"] = rc
        rec["random_ok"] = bool((rc["any"]["beats"] or 0) >= 0.95 and (rc["same"]["beats"] or 0) >= 0.95)
        nb = VA.nearby(v, u)
        rec["nearby"] = nb
        rec["nearby_ok"] = bool(nb) and all((x["mean_r"] or -1) > 0 for x in nb)
        train_t = S.V.trades(v, u, D.START, D.TRAIN_END)
        rec["demo"] = demo(v, u, t1, t2, train_t)
        rec["pass"] = bool(g["all"] and rec["random_ok"] and rec["nearby_ok"])
        with RES.open("a") as fh:
            fh.write(json.dumps(rec, default=float) + "\n")
        print(i, "PASS" if rec["pass"] else "fail", {k: s.get(k) for k in ("n", "mean_r", "t_day")}, "random", rc["any"], rc["same"],
              "nearby_ok", rec["nearby_ok"], "gates_fail", [k for k, x in g.items() if not x and k != "all"], flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["cheap", "full"])
    ap.add_argument("--ids", nargs="+", required=True)
    ap.add_argument("--draws", type=int, default=200)
    a = ap.parse_args()
    if len(a.ids) == 1 and a.ids[0].endswith(".json"):
        a.ids = json.load(open(a.ids[0]))
    a.ids = [x for i in a.ids for x in i.split()]
    {"cheap": cmd_cheap, "full": cmd_full}[a.cmd](a)
