"""Basis search: a frozen YAML through the REAL engine (crypto_round2.run_coin = batch.stock_spec + engine.run at 1x
and 2x costs, the app's crypto costs), on every coin of the panel, cut at 2024-07-01 (lib's guarded loaders and the
research basis() hook). Trades are kept by point-in-time membership of the entry month and by window, then graded with
crypto_round2.evaluate (batch.detail: pooled stats, gates, demo account, grade).

  .venv/bin/python -I scripts/research/crypto_round7/basis/engine_run.py <spec.yaml> <top100|top250> [more specs...]
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402  (guard + hooks before crypto_round2 runs anything)
import features as F  # noqa: E402

VAL_YEARS = (lib.CUT - lib.VAL_START).days / 365.25
TRAIN_YEARS = (lib.TRAIN_END - lib.TRAIN_START).days / 365.25


def _coin(a):
    return lib.r2.run_coin(a)


def trades(spec: str) -> pd.DataFrame:
    """Every trade of every panel coin (1x and 2x rows, `x2`), cached by spec content."""
    key = hashlib.sha1(Path(spec).read_bytes()).hexdigest()[:12]
    f = lib.OUT / "engine" / f"{Path(spec).stem}-{key}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    f.parent.mkdir(parents=True, exist_ok=True)
    with mp.get_context("fork").Pool(4) as pool:
        parts = pool.map(_coin, [(spec, "swing", s, "2017-01-01", "2024-07-01") for s in F.coins()], chunksize=2)
    t = pd.concat([p for p in parts if len(p)], ignore_index=True)
    assert t["entry_time"].max() < lib.CUT and t["exit_time"].max() < lib.CUT
    t.to_parquet(f)
    return t


def sets(t: pd.DataFrame, uni: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    mem = lib.members(uni)
    m = lib.r2.member_mask(t, mem)
    tr = t[m & (t["entry_time"] >= lib.TRAIN_START) & (t["entry_time"] < lib.TRAIN_END)]
    va = t[m & (t["entry_time"] >= lib.VAL_START) & (t["entry_time"] < lib.CUT)]
    return tr, va


def report(spec: str, uni: str) -> dict:
    t = trades(spec)
    tr, va = sets(t, uni)
    out = {"spec": spec, "uni": uni,
           "val": lib.r2.evaluate(va, tr, "swing", VAL_YEARS),
           "train": lib.r2.evaluate(tr, tr.iloc[:0], "swing", TRAIN_YEARS)}
    for k in ("val", "train"):
        out[k].pop("gates", None)
    lib.log(out, "engine_runs.jsonl")
    return out


if __name__ == "__main__":
    uni = sys.argv[2]
    for s in [sys.argv[1], *sys.argv[3:]]:
        print(json.dumps(report(s, uni), default=str)[:3500])
