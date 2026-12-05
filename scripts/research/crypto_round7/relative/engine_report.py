"""Real engine on a version (frozen YAML via spec_io): crypto_round2 harness (batch.stock_spec + engine.run at 1x and 2x
costs), cut bars, point-in-time member months, demo account and the batch figures for the validation window."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, dsl_ext  # noqa: E401, F401  (dsl_ext patches the DSL with pair())
import engine_check as ec, spec_io, versions as V, checks

r2 = lib.r2
(lib.OUT / "specs").mkdir(exist_ok=True)

def members_for(uni: str):
    if uni == "perp":
        return {m: sorted(s) for m, s in lib.perp_flags().items()}
    return lib.members(uni)

def write_spec(name: str, v: dict, summary: str, header: list[str], path: Path | None = None) -> Path:
    p = path or lib.OUT / "specs" / f"{name}.yaml"
    p.write_text(spec_io.to_yaml(v, name, summary, header))
    return p

def engine_trades_for(path: Path, workers: int = 3) -> pd.DataFrame:
    P = V.panel()
    ec_workers = workers
    t = ec.r2.all_trades(str(path), "swing", sorted(set(P.sym)), "2017-08-01", f"{lib.CUT:%Y-%m-%d}", workers=ec_workers)
    if len(t):
        assert t["entry_time"].max() < lib.CUT and t["exit_time"].max() < lib.CUT
    return t

def engine_val(path: Path, v: dict, workers: int = 3) -> tuple[dict, pd.DataFrame]:
    t = engine_trades_for(path, workers)
    mem = r2.member_mask(t, members_for(v["uni"]))
    et = t["entry_time"]
    oos = t[mem & (et >= lib.VAL_START) & (et < lib.CUT)]
    ref = t[mem & (et < lib.TRAIN_END)]
    res = r2.evaluate(oos, ref, "swing", checks.VAL_YEARS)
    one = oos[~oos["x2"]]
    res["engine_n"], res["engine_r"] = int(len(one)), float(one["r"].mean()) if len(one) else None
    return res, oos
