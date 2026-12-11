"""IDX round 12, step 1 (2026-12-10): one pass per stock over the cached window, every strategy and exit version.

Rules fixed in scripts/research/idx_round12/PREREG.md before this ran. For each stock of the round 6 universe
(today's All IDX listing, pump-reviewed stocks skipped) on the round 6 bars (Yahoo daily, 2009-01-01 to 2026-11-28,
end exclusive), the real engine runs the six alive IDX daily strategies, each in seven exit versions (X0 = the file
as it is; X1-X6 = specs/<stem>--X<n>.yaml, written by `specs`). A version only changes exits, so a stock without a
plain (X0) trade has no fill and is not rerun.
For every X0 trade it also keeps the signal bar (the bar before the fill; for a buy stop the earliest bar in the
`within_bars` sessions before the fill whose entry was true), the meta-model's numeric features at that bar
(edgewise.quant.metalabel.bar_features with IHSG and breadth), the scan's six chart confirmations on the 600 bars up
to it (hunt.confirmations; relative strength is redone in `meta.py` against the liquid median, as the live scan does),
and a triple-barrier label (+2R / stop / 20 sessions, reported only).
It also keeps each stock's bars (panel) for the sector ranks and the new families.

  .venv/bin/python scripts/research/idx_round12/collect.py specs     # write the exit-version specs
  .venv/bin/python scripts/research/idx_round12/collect.py run [--workers 4] [--limit N]

Writes data/results/research/idx_round12/{trades.parquet, panel.pkl, collect.json}.
"""
from __future__ import annotations

import argparse
import copy
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import idx_round6_harness as h6

from edgewise.backtest import batch, engine, pumps
from edgewise.data import breadth
from edgewise.data.market import load_ohlcv
from edgewise.quant import metalabel as ml
from edgewise.screener import hunt
from edgewise.strategies.spec import load_spec

ROOT = h6.ROOT
OUT = ROOT / "data" / "results" / "research" / "idx_round12"
SPECS = HERE / "specs"
STRATS = ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11",
          "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep"]
VARIANTS = {
    "X1": {"manage": {"partials": [{"at_r": 1, "pct": 33}], "breakeven_at_r": 1}},
    "X2": {"manage": {"partials": [{"at_r": 2, "pct": 50}], "breakeven_at_r": 1}},
    "X3": {"manage": {"lock": [{"at_r": 2, "to_r": 1}, {"at_r": 3, "to_r": 2}, {"at_r": 5, "to_r": 3.5}]}},
    "X4": {"manage": {"take_early": {"long": "rsi(close, 14) > 80", "min_r": 2}}},
    "X5": {"soft_time_stop_bars": 20},
    "X6": {"target": {"type": "percent", "value": 15}},
}
TAIL = 600  # bars handed to hunt.confirmations (EMA200 settles; the live scan reads the Brief panel)


def spec_path(stem: str, x: str) -> Path:
    return ROOT / "strategies" / f"{stem}.yaml" if x == "X0" else SPECS / f"{stem}--{x}.yaml"


def write_specs() -> None:
    SPECS.mkdir(exist_ok=True)
    for stem in STRATS:
        base = yaml.safe_load((ROOT / "strategies" / f"{stem}.yaml").read_text(encoding="utf-8"))
        for x, change in VARIANTS.items():
            d = copy.deepcopy(base)
            ex = d["exit"]
            if "manage" in change:  # replace only the keys the version names
                ex["manage"] = {**(ex.get("manage") or {}), **change["manage"]}
            else:
                ex.update(change)
            d["name"] = f"{d['name']} {x}"
            d["status"] = "idea"
            d["summary"] = f"Round 12 exit version {x} of {stem} (research only): {json.dumps(change)}"
            (SPECS / f"{stem}--{x}.yaml").write_text(
                f"# Round 12 research spec (scripts/research/idx_round12/PREREG.md, part 3): {stem} with exit {x}.\n"
                + yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding="utf-8")
            load_spec(SPECS / f"{stem}--{x}.yaml")  # refuses a wrong manage block
    print(f"wrote {len(STRATS) * len(VARIANTS)} specs to {SPECS.relative_to(ROOT)}")


# ── worker ───────────────────────────────────────────────────
BENCH: pd.Series | None = None
CFG: dict[str, Any] = {}


def _init(bench: pd.Series) -> None:
    global BENCH, CFG
    BENCH, CFG = bench, hunt.config()


@lru_cache(maxsize=64)
def _spec(path: str):
    return load_spec(path)


def _within(stem: str) -> int:
    st = ((_spec(str(spec_path(stem, "X0"))).raw.get("entry") or {}).get("stop") or {})
    return int(st.get("within_bars") or 0)


def job(sym: str) -> dict[str, Any] | None:
    try:
        df = h6.bars(sym)
    except Exception as e:  # noqa: BLE001 - a stock without data is reported, not fatal
        return {"symbol": sym, "error": str(e)[:120]}
    if len(df) < batch.MIN_BARS:
        return {"symbol": sym, "error": f"{len(df)} bars"}
    df.attrs["ppy"] = 242
    cap, soft = (int(batch.MODES[h6.MODE][k]) for k in ("cap_days", "soft_days"))
    rules = pumps.filter_rules("idx", 1)
    feats = ml.bar_features(df, BENCH, breadth.for_bars(df, 50), breadth.for_bars(df, 200))
    hi, lo = df["high"].to_numpy(float), df["low"].to_numpy(float)
    out: list[dict[str, Any]] = []
    errors: list[str] = []
    for stem in STRATS:
        had = False
        for x in ("X0", *VARIANTS):
            if x != "X0" and not had:
                break
            try:
                s = batch.stock_spec(_spec(str(spec_path(stem, x))), h6.MODE, sym, cap, rules, soft)
                res = engine.run(s, df, sym)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{stem} {x}: {type(e).__name__}: {str(e)[:80]}")
                continue
            t = res.trades
            if t.empty:
                continue
            had = True
            le = res.signals["long_entry"].to_numpy(bool)
            w = _within(stem)
            pos = df.index.get_indexer(t["entry_time"])
            for (_, r), j in zip(t.iterrows(), pos, strict=True):
                cost = abs(float(r["entry"]) * float(r["qty"]))
                if not cost:
                    continue
                rec = {"strategy": stem, "x": x, "symbol": sym, "entry_time": int(r["entry_time"].timestamp()),
                       "exit_time": int(r["exit_time"].timestamp()), "entry": float(r["entry"]),
                       "stop": float(r["stop"]), "pct": 100 * float(r["pnl"]) / cost, "r": float(r["r"]),
                       "bars": int(r["bars"]), "reason": str(r["reason"]), "mfe_r": float(r["mfe_r"]),
                       "mae_r": float(r["mae_r"]), "partials": int(r["partials"])}
                if x == "X0":
                    cand = [k for k in range(max(j - w, 0), j) if le[k]] if w else ([j - 1] if j > 0 and le[j - 1] else [])
                    if not cand:
                        errors.append(f"{stem}: no signal bar before {r['entry_time']}")
                        continue
                    si = cand[0]
                    rec["sig_time"] = int(df.index[si].timestamp())
                    rec |= {k: float(v) for k, v in feats.iloc[si].items()}
                    try:
                        fl = hunt.confirmations(df.iloc[max(0, si - TAIL + 1):si + 1], "long", CFG, None)["flags"]
                    except Exception:  # noqa: BLE001 - too few bars for a chart check: no flags, as the scan does
                        fl = {}
                    rec |= {f"f_{k}": float(bool(fl.get(k))) if fl else np.nan for k in ml.FLAGS}
                    R = float(r["entry"]) - float(r["stop"])
                    rec["tb"] = ml.triple_barrier(hi, lo, j, float(r["entry"]) + 2 * R, float(r["stop"]), 20)[0]
                out.append(rec)
    day = ml.days(df.index, "Asia/Jakarta")
    panel = {"day": day.to_numpy("datetime64[D]").astype(np.int32),
             **{k: df[k].to_numpy(np.float32) for k in ("open", "high", "low", "close", "volume")}}
    return {"symbol": sym, "trades": out, "panel": panel, "errors": errors}


def run(workers: int, limit: int | None) -> None:
    t0 = time.monotonic()
    OUT.mkdir(parents=True, exist_ok=True)
    tb = breadth.table("idx")
    assert tb is not None and tb.index[0] < pd.Timestamp("2010-01-01"), "breadth table starts after 2009"
    bench = load_ohlcv("IDX:COMPOSITE", "1d", "2008-01-01", h6.END)["close"]
    uni = h6.universe()[:limit] if limit else h6.universe()
    trades, panel, errs, bad = [], {}, [], []
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(bench,)) as ex:
        for n, res in enumerate(ex.map(job, uni, chunksize=4)):
            if res is None or "error" in res:
                bad.append(res)
                continue
            trades += res["trades"]
            panel[res["symbol"]] = res["panel"]
            errs += [f"{res['symbol']} {e}" for e in res["errors"]]
            if n % 100 == 0:
                print(f"{n}/{len(uni)} stocks, {len(trades)} trades, {time.monotonic() - t0:.0f}s", flush=True)
    td = pd.DataFrame(trades)
    td.to_parquet(OUT / "trades.parquet")
    with open(OUT / "panel.pkl", "wb") as f:
        pickle.dump(panel, f)
    meta = {"stocks": len(uni), "with_bars": len(panel), "no_data": len(bad), "trades": len(td),
            "by": td.groupby(["strategy", "x"]).size().unstack().to_dict() if len(td) else {},
            "errors": errs[:50], "n_errors": len(errs), "seconds": round(time.monotonic() - t0)}
    (OUT / "collect.json").write_text(json.dumps(meta, indent=1, default=str))
    print(json.dumps({k: meta[k] for k in ("stocks", "with_bars", "no_data", "trades", "n_errors", "seconds")}))
    print("errors (first 5):", errs[:5])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("specs")
    r = sub.add_parser("run")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "specs":
        write_specs()
    else:
        run(a.workers, a.limit)
