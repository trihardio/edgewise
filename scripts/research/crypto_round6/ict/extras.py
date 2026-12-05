"""Extras for the report: parents on training and validation (BTC/ETH/SOL and PIT top 10), and every exit plan beside the plain one
for chosen versions. Writes data/results/research/crypto_round6/ict/extras.json.

  .venv/bin/python -I scripts/research/crypto_round6/ict/extras.py parents
  .venv/bin/python -I scripts/research/crypto_round6/ict/extras.py plans ID1 ID2 ...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import search as S  # noqa: E402
import select_train as ST  # noqa: E402
import validate as VA  # noqa: E402
import versions as V  # noqa: E402
from check_equiv import V2, V3, V4, V5  # noqa: E402

F = core.OUT / "extras.json"


def put(key: str, val) -> None:
    d = json.loads(F.read_text()) if F.exists() else {}
    d[key] = val
    F.write_text(json.dumps(d, indent=1, default=float))


def brief(t1, t2):
    if t1.empty:
        return {"n": 0}
    s = VA.summarize(t1, t2)
    return {k: s.get(k) for k in ("n", "days", "per_year", "win", "be_win", "mean_r", "mean_r_2x", "pf", "t_day", "t_cl", "yr")}


def parents() -> None:
    out = {}
    for name, v in (("v2", V2), ("v3", V3), ("v4", V4), ("v5", V5)):
        for uk in ("base3", "top10"):
            u = D.universe(uk)
            tr = V.trades(v, u, D.START, D.TRAIN_END)
            tr2 = V.trades(v, u, D.START, D.TRAIN_END, x2=True)
            va, va2 = VA.val_trades(v, u), VA.val_trades(v, u, True)
            out[f"{name}-{uk}"] = {"train": brief(tr, tr2), "val": brief(va, va2)}
            print(name, uk, "train", out[f"{name}-{uk}"]["train"].get("n"), out[f"{name}-{uk}"]["train"].get("mean_r"),
                  "val", out[f"{name}-{uk}"]["val"].get("n"), out[f"{name}-{uk}"]["val"].get("mean_r"), flush=True)
    put("parents", out)


def plans(ids: list[str]) -> None:
    rows = {r["id"]: r for r in ST.load_all()}
    out = {}
    for i in ids:
        v0 = rows[i]["v"]
        u = D.universe(v0.get("u", "top10"))
        res = {}
        for name, mg in S.MANAGE.items():
            v = {**v0, "manage_name": name, "manage": mg}
            tr = V.trades(v, u, D.START, D.TRAIN_END)
            va, va2 = VA.val_trades(v, u), VA.val_trades(v, u, True)
            res[str(name)] = {"train_n": int(len(tr)), "train_R": round(float(tr["r"].mean()), 4) if len(tr) else None,
                              "val_n": int(len(va)), "val_R": round(float(va["r"].mean()), 4) if len(va) else None,
                              "val_R_2x": round(float(va2["r"].mean()), 4) if len(va2) else None,
                              "val_win": round(float((va["r"] > 0).mean()), 3) if len(va) else None}
        out[i] = {"own": v0.get("manage_name"), "plans": res}
        print(i, "own", v0.get("manage_name"), {k: (x["train_R"], x["val_R"]) for k, x in res.items()}, flush=True)
    put("plans", {**(json.loads(F.read_text()).get("plans", {}) if F.exists() else {}), **out})


if __name__ == "__main__":
    if sys.argv[1] == "parents":
        parents()
    else:
        plans(sys.argv[2:])
