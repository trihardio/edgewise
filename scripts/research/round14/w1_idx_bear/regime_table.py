"""Round 14 W1 task 2: the existing IDX daily rules through the official engine, every stock, 2000-2026, 1x and 2x
costs; trades labelled by the regime of their signal session (PREREG.md, task 2). Hourly rules: round 13 W1's engine
trades relabelled (`hourly`).

  .venv/bin/python scripts/research/round14/w1_idx_bear/regime_table.py run [--workers 4] [--limit N]
  .venv/bin/python scripts/research/round14/w1_idx_bear/regime_table.py hourly
Writes out/daily_trades.parquet, out/hourly_trades.parquet.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

STRATS = ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11",
          "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep", "idx-foreign-accumulation"]
FLOOR = "sma(close * volume, 20) >= 5000000000"   # live scan floor, config/screener.yaml hunter.liquidity.idx_min_value
MODE, CAP, SOFT = "swing", 126, 105                # batch.MODES["swing"] cap_days / soft_days, as official batches


@lru_cache(maxsize=16)
def _spec(stem: str):
    from edgewise.strategies.spec import load_spec
    return load_spec(C.ROOT / "strategies" / f"{stem}.yaml")


def stock_frame(sym: str, d: pd.DataFrame) -> pd.DataFrame:
    df = d[["open", "high", "low", "close", "volume"]].copy()
    df.index = pd.DatetimeIndex(d.index).tz_localize("UTC")  # load_ohlcv stamps IDX daily bars at 00:00 UTC
    df.attrs["symbol"] = sym
    df.attrs["ppy"] = 242
    return df


def run_stock(sym: str, d: pd.DataFrame, stems: list[str], ks=(1.0, 2.0), extra: list[str] | None = None,
              spec_override=None) -> tuple[list[dict], list[str]]:
    """Engine trades of `stems` on one stock at each cost multiple, with the signal session of each trade."""
    from edgewise.backtest import batch, engine, pumps
    df = stock_frame(sym, d)
    if len(df) < batch.MIN_BARS:
        return [], []
    rules = [*pumps.filter_rules("idx", 1), FLOOR, *(extra or [])]
    days_num = ((d.index - C.DAY0).days).to_numpy()
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    _, up_locked, lock_dn, full_dn, _ = C.lock_flags(days_num, o, h, l, c)
    out, errors = [], []
    for stem in stems:
        sp = spec_override(stem) if spec_override else _spec(stem)
        w = int(((sp.raw.get("entry") or {}).get("stop") or {}).get("within_bars") or 0)
        s = batch.stock_spec(sp, MODE, sym, CAP, rules, SOFT)
        for k in ks:
            try:
                costs = None if k == 1.0 else engine.Costs.from_spec(s).scaled(k)
                res = engine.run(s, df, sym, costs=costs)
            except Exception as e:  # noqa: BLE001 - reported, not fatal
                errors.append(f"{sym} {stem} k{k}: {type(e).__name__}: {str(e)[:80]}")
                continue
            t = res.trades
            if t.empty:
                continue
            le = res.signals["long_entry"].to_numpy(bool)
            pos = df.index.get_indexer(t["entry_time"])
            xpos = df.index.get_indexer(t["exit_time"])
            for (_, r), j, xj in zip(t.iterrows(), pos, xpos, strict=True):
                cost = abs(float(r["entry"]) * float(r["qty"]))
                if not cost:
                    continue
                cand = [q for q in range(max(j - w, 0), j) if le[q]] if w else ([j - 1] if j > 0 and le[j - 1] else [])
                if not cand:
                    errors.append(f"{sym} {stem}: no signal bar before {r['entry_time']}")
                    continue
                out.append({"strategy": stem, "k": k, "sym": sym, "sig_day": d.index[cand[0]],
                            "entry_day": d.index[j], "exit_day": d.index[xj], "entry": float(r["entry"]),
                            "stop": float(r["stop"]), "r": float(r["r"]), "pct": 100 * float(r["pnl"]) / cost,
                            "bars": int(r["bars"]), "reason": str(r["reason"]),
                            "entry_up_locked": bool(up_locked[j]), "exit_dn_locked": bool(full_dn[xj] or lock_dn[xj])})
    return out, errors


def _job(sym: str) -> tuple[list[dict], list[str]]:
    return run_stock(sym, C.panel()[sym], STRATS)


def run(workers: int, limit: int | None) -> None:
    syms = sorted(C.panel())[: limit or None]
    t0 = time.time()
    rows, errs = [], []
    with ProcessPoolExecutor(workers) as ex:
        for out, e in ex.map(_job, syms, chunksize=4):
            rows += out
            errs += e
    C.OUT.mkdir(exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_parquet(C.OUT / ("daily_trades.parquet" if not limit else "daily_trades_test.parquet"), index=False)
    (C.OUT / "daily_errors.txt").write_text("\n".join(errs))
    print(f"{len(syms)} stocks, {len(df)} trades, {len(errs)} errors, {time.time() - t0:.0f}s")


def hourly() -> None:
    src = C.ROOT / "data/results/research/idx_round13/w1_replay"
    reg = C.regimes()
    lab = reg["regime"]
    frames = []
    for f, window in (("trades_replay.pkl", "kaggle_2020_2023"), ("trades_design.pkl", "app_2025_2026")):
        t = pd.read_pickle(src / f)
        t = t[(t["uni"] == "A") & ~t["jump_span"] & ~t["lock_entry"]].copy()
        sig_day = t["sig_time"].dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
        pos = lab.index.searchsorted(sig_day, side="left") - 1  # the last session dated before the signal's day
        t["regime"] = np.where(pos >= 0, lab.to_numpy()[np.maximum(pos, 0)], "none")
        t["label_day"] = lab.index[np.maximum(pos, 0)]
        t["sig_day"], t["window"] = sig_day, window
        t["entry_day"] = t["entry_time"].dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
        frames.append(t[["strat", "k", "code", "sig_day", "label_day", "entry_day", "r", "pct", "reason", "window",
                         "regime"]].rename(columns={"strat": "strategy", "code": "sym"}))
    out = pd.concat(frames, ignore_index=True)
    C.OUT.mkdir(exist_ok=True)
    out.to_parquet(C.OUT / "hourly_trades.parquet", index=False)
    print(out.groupby(["window", "k"]).size().to_dict())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "hourly"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    run(a.workers, a.limit) if a.cmd == "run" else hourly()
