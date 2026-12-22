"""Proof: the X2 walker (x2.run, mode="engine") against the official engine (src/edgewise/backtest/engine.run) with the
live YAML, on every Binance coin with a spot listing day, trades entered before 2024-07-01 (X2 design window; later
trades are dropped before any number is computed). Same daily bars, same costs (taker 0.05%, slippage by class, the
engine's flat 0.01% per 8h). listing_age() is served from the spot cache by replacing `expr._spot_start` in this
process only (no file is edited). Writes out/prove_x2.json and out/prove_x2_pairs.csv.
"""
from __future__ import annotations

import json
import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import lib  # noqa: E402
import listing  # noqa: E402
import x2  # noqa: E402

sys.path.insert(0, str(lib.ROOT / "src"))
from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies import expr  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

SPEC = load_spec(lib.ROOT / "strategies" / "crypto-listing-decay-short.yaml")


LIST: dict = {}   # symbol -> listing day used by this phase (core.listing_day)


def _spot_start(symbol: str):
    f = LIST.get(symbol.partition(":")[2].removesuffix(".P"))
    return None if f is None else np.asarray([f.tz_localize(None).to_datetime64()], dtype="datetime64[ns]")


expr._spot_start = _spot_start


def one(row: dict) -> tuple[pd.DataFrame, pd.DataFrame] | None:
    import core
    sym, ex = row["symbol"], row["exchange"]
    f, _ = core.listing_day(row)
    if f is None:
        return None
    LIST[sym] = f.normalize()   # a listing DAY (the live code reads a daily kline open, 00:00)
    h1 = lib.bars(ex, sym, "1h", row.get("last_traded_bar"), row.get("first_traded_bar"))
    if h1 is None or h1.empty:
        return None
    d = x2.daily(h1)
    if len(d) < 6:
        return None
    slip = lib.slip_of(sym)
    fee = lib.FEE[ex]
    costs = engine.Costs(fee * 100, fee * 100, slip * 10_000, 0.0, 0.01)
    name = f"{ex.upper()}:{sym}.P"
    d.attrs["symbol"] = name
    res = engine.run(SPEC, d, name, costs=costs)
    te = res.trades
    if not te.empty:
        te = te.assign(sym=sym)
    tm = pd.DataFrame(x2.run(d, f, x2.P(), fee, slip, mode="engine", sym=sym))
    return te, tm


def main(limit: int | None = None) -> None:
    import core
    rows = core.coins().to_dict("records")[:limit]
    syms = [r["symbol"] for r in rows]
    E, M = [], []
    for row in rows:
        r = one(row)
        if r is None:
            continue
        te, tm = r
        if not te.empty:
            E.append(te)
        if not tm.empty:
            M.append(tm)
    e = pd.concat(E, ignore_index=True)
    m = pd.concat(M, ignore_index=True)
    e["time"] = pd.to_datetime(e["entry_time"], utc=True)
    e = e[e["time"] < lib.X2_CUT]
    m = m[m["time"] < lib.X2_CUT]
    p = e[["sym", "time", "r", "reason"]].merge(m[["sym", "time", "R", "why"]], on=["sym", "time"], how="outer",
                                                  indicator=True)
    both = p[p["_merge"] == "both"]
    res = {"coins_run": len(syms), "bybit_only_trades_engine": int(e["sym"].isin([r["symbol"] for r in rows if r["exchange"] == "bybit"]).sum()), "engine_trades": int(len(e)), "walker_trades": int(len(m)),
           "matched": int(len(both)), "engine_only": int((p["_merge"] == "left_only").sum()),
           "walker_only": int((p["_merge"] == "right_only").sum()),
           "max_abs_R_diff": float((both["r"] - both["R"]).abs().max()) if len(both) else None,
           "same_reason": float((both["reason"] == both["why"]).mean()) if len(both) else None,
           "engine_meanR": round(float(e["r"].mean()), 5), "walker_meanR": round(float(m["R"].mean()), 5)}
    (lib.HERE / "out").mkdir(exist_ok=True)
    (lib.HERE / "out" / "prove_x2.json").write_text(json.dumps(res, indent=1))
    p.to_csv(lib.HERE / "out" / "prove_x2_pairs.csv", index=False)
    print(json.dumps(res))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
