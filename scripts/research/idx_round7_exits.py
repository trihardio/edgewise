"""IDX and US strategies: the round 3 exit plans, IN-SAMPLE trades only (no out-of-sample figure is computed).

Rule: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md, section "Other markets".
Every stock runs as the batch runs it (batch.stock_spec with the clean filter, caps in the stock's own bars, the
per-stock 70% bar cut); trades after the cut are dropped before anything is measured. Cached bars only.

The stocks, window, mode and filter come from a saved batch (default: the IDX hourly one), so nothing is refetched.

  .venv/bin/python -I scripts/research/idx_round7_exits.py strategies/idx-intraday-rsi2-snapback-v3.yaml ...
  .venv/bin/python -I scripts/research/idx_round7_exits.py strategies/nasdaq-gap-drift.yaml:ad0b1a2def38 ...
"""

from __future__ import annotations

import copy
import dataclasses
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2 as r2
from crypto_round3 import EVERY

from edgewise.backtest import batch, engine, pumps
from edgewise.data.market import load_ohlcv
from edgewise.strategies import expr
from edgewise.strategies.spec import build_signals, load_spec

IDX_JOB = "d97c76fc7cfa"  # All IDX, 838 stocks, hourly, 2024-12-08 to 2026-11-28, clean filter


def run_stock(args: tuple[str, str, dict]) -> pd.DataFrame:
    path, sym, job = args
    spec, out, mode = load_spec(path), [], job["mode"]
    m = batch.market_of(sym)
    try:
        tf = batch.bar_tf(spec, mode, sym)
        df = batch.closed_bars(load_ohlcv(sym, tf, job["start"], job["end"]), tf, market=m)
        if len(df) < batch.MIN_BARS:
            return pd.DataFrame()
        per_day = 1 if tf == "1d" else batch.bars_per_day(df, batch.MARKETS[m]["tz"])
        cap, soft = ((int(batch.MODES[mode][k]) * per_day if batch.MODES[mode][k] else None) for k in ("cap_days", "soft_days"))
        rules = pumps.filter_rules(m, per_day) if job["filter"] == "clean" else None
        s = batch.stock_spec(spec, mode, sym, cap, rules, soft)
        sig = build_signals(s, df)
    except Exception:  # noqa: BLE001 - a stock the batch could not test either
        return pd.DataFrame()
    cut, ev = df.index[int(len(df) * 0.7)], expr.Evaluator(df)
    for plan, man in EVERY.items():
        rule = ((man or {}).get("take_early") or {}).get("long")
        sg = sig.assign(early_long=ev.eval_bool(rule) if rule else False, early_short=False)
        engine.build_signals = lambda _s, _d, g=sg: g
        sp = dataclasses.replace(s, exit={**copy.deepcopy(s.exit), "manage": man})
        c = engine.Costs.from_spec(sp)
        for x2 in (False, True):
            t = engine.run(sp, df, sym, costs=c.scaled(2.0) if x2 else c).trades
            if not t.empty and len(t := t[t["entry_time"] < cut].copy()):
                t["symbol"], t["x2"], t["plan"], t["mid"] = sym, x2, plan, df.index[int(len(df) * 0.35)]
                out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def main() -> None:
    detail, market = batch.detail, {"m": "idx"}
    batch.detail = lambda rows, pools, mode, _m, x: detail(rows, pools, mode, market["m"], x)  # evaluate() says crypto
    for arg in sys.argv[1:]:
        path, _, jid = arg.partition(":")
        job = json.loads((r2.ROOT / "data" / "results" / "batch" / f"{jid or IDX_JOB}.json").read_text())
        syms = [s if isinstance(s, str) else s[0] for s in job["symbols"]]
        market["m"] = batch.market_of(syms[0])
        skip = pumps.reviewed(market["m"]) if job["filter"] == "clean" else {}
        keep = {k: job[k] for k in ("start", "end", "mode", "filter")}
        with ProcessPoolExecutor(6) as ex:
            parts = [p for p in ex.map(run_stock, [(path, s, keep) for s in syms if s not in skip], chunksize=4) if not p.empty]
        print(f"{Path(path).stem}: {len(syms)} stocks, {keep['mode']}, in-sample only", flush=True)
        if not parts:
            print("  no trades")
            continue
        t = pd.concat(parts, ignore_index=True)
        years = (t["entry_time"].max() - t["entry_time"].min()).days / 365.25
        for plan in EVERY:
            x = t[t["plan"] == plan]
            if x.empty:
                print(f"  {plan:8s} no trades")
                continue
            v, one = r2.evaluate(x, x, keep["mode"], years), x[~x["x2"]]
            h = [round(float(g.mean()), 3) if len(g) else None for g in (one[one["entry_time"] < one["mid"]]["r"], one[one["entry_time"] >= one["mid"]]["r"])]
            print(f"  {plan:8s} n {v['trades']:4d} win {v['win_pct']}% R {v['exp_r']} halves {h} pf {v['pf']} x2 {v['x2_r']} "
                  f"demo {v['demo_pct']}% dd {v['demo_dd']} avgwin {v['avg_win_pct']}%", flush=True)


if __name__ == "__main__":
    main()
