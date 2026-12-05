"""Fast path against the engine: full engine runs of a version's DSL spec on every coin, with entries kept only in
member months (the real build_signals frame, entry flags masked by membership), must give the same trades (coin,
entry time, R) as fast.trades. Also reports the round-2 style (no mask, non-member trades dropped afterwards)."""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import common as C  # noqa: E402
import custom  # noqa: E402,F401
import search as S  # noqa: E402
import space as P  # noqa: E402
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies.spec import build_signals, load_spec  # noqa: E402


def engine_member_trades(a: tuple) -> pd.DataFrame:
    """One coin, full engine run, entries only in member months. cost_mult scales the costs."""
    spec_path, sym, months, cost_mult = a
    spec = load_spec(spec_path)
    out = []
    orig = engine.build_signals
    for k, seg in enumerate(S.coin_segments(sym)):
        s = batch.stock_spec(spec, "swing", f"BINANCE:{sym}", S.CAP_DAYS, None, int(batch.MODES["swing"]["soft_days"]))
        sig = build_signals(s, seg)
        em = pd.Series(seg.index.strftime("%Y-%m"), index=seg.index).shift(-1).isin(months).to_numpy()
        sig["long_entry"] = sig["long_entry"].to_numpy(bool) & em
        sig["short_entry"] = sig["short_entry"].to_numpy(bool) & em
        costs = engine.Costs.from_spec(s)
        if cost_mult != 1:
            costs = costs.scaled(cost_mult)
        engine.build_signals = lambda sp, df, _s=sig: _s
        try:
            t = engine.run(s, seg, f"BINANCE:{sym}", costs=costs).trades
        finally:
            engine.build_signals = orig
        if not t.empty:
            t = t.copy()
            t["symbol"], t["listing"] = sym, k
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def engine_trades(v: dict, cost_mult: float = 1.0, workers: int = 3) -> pd.DataFrame:
    v = P.full(v)
    f = S.TRADES / f"{P.vid(v)}-member-x{cost_mult:g}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    p = str(S.write_spec(v))
    mem = C.members(v["uni"])
    syms = C.ever(mem)
    months = {s: {m for m, x in mem.items() if s in x} for s in syms}
    with ProcessPoolExecutor(workers) as ex:
        parts = [x for x in ex.map(engine_member_trades, [(p, s, months[s], cost_mult) for s in syms], chunksize=4)
                 if not x.empty]
    t = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    t.to_parquet(f)
    return t


def compare(v: dict) -> dict:
    import fast as F
    a = F.trades(v)
    b = engine_trades(v)
    ka = pd.DataFrame({"symbol": a["symbol"], "et": pd.to_datetime(a["entry_time"]), "ra": a["r"]})
    kb = pd.DataFrame({"symbol": b["symbol"], "et": b["entry_time"], "rb": b["r"]})
    j = ka.merge(kb, on=["symbol", "et"], how="outer", indicator=True)
    both = j[j["_merge"] == "both"]
    return {"vid": P.vid(v), "fast": len(a), "engine": len(b), "only_fast": int((j["_merge"] == "left_only").sum()),
            "only_engine": int((j["_merge"] == "right_only").sum()),
            "max_r_diff": float(np.abs(both["ra"] - both["rb"]).max()) if len(both) else None}


if __name__ == "__main__":
    import json
    vs = [{}, {"conds": ["don55", "e50", "rs50"], "ms": 1, "mkt": "br50_5", "rx": 0, "stop": 2.5, "xm": 20},
          {"conds": ["sq", "don20"], "ms": 2, "mkt": "b200", "man": "none", "uni": 100},
          {"side": "S", "conds": ["don20", "e100"], "ms": 2, "mkt": "b200", "stop": 2.5, "xm": 10, "cap": 60}]
    for v in vs:
        r = compare(v)
        C.log({"what": "fast vs engine", "v": P.full(v), **r}, "diagnostics.jsonl")
        print(json.dumps(r), flush=True)
