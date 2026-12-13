"""The 3 US rules x exit variants x SPY-regime-subset gates through the official engine (W5 PREREG).

usage: us_run.py [--limit N]  -> out/us_trades.pkl
Per Nasdaq-100 stock (bars data/cache/round4_bars), per rule, per exit variant (U = unchanged, E1, E2), per entry mask
("all" or a non-empty subset of the SPY label of the signal session), per k in (1, 2): engine.run on the batch's own
swing-mode copy of the spec (batch.stock_spec, cap 126 / soft 105 bars, the US batch filter rules), with `long_entry`
ANDed with the mask. The label of a signal = SPY label of the signal bar's session (closes up to it).
"""
from __future__ import annotations

import copy
import itertools
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
from edgewise.backtest import batch, engine, pumps  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

BARS = C.ROOT / "data/cache/round4_bars"
RULES = {"gap-drift": "nasdaq-gap-drift", "oversold-reversal": "nasdaq-oversold-reversal",
         "harmonic-prz": "nasdaq-harmonic-prz-swing"}
VARIANTS = {  # fixed in PREREG: rule -> {variant: edit of the exit block}
    "gap-drift": {"E1": {"time_stop_bars": 10}, "E2": {"time_stop_bars": 40}},
    "oversold-reversal": {"E1": {"target": {"type": "none"}}, "E2": {"stop": {"type": "atr", "length": 14, "mult": 3.0}}},
    "harmonic-prz": {"E1": {"target": {"type": "percent", "value": 8}}, "E2": {"stop": {"type": "atr", "length": 14, "mult": 3.0}}},
}
LABELS = ("bull", "mixed", "bear")
SUBSETS = [("all",)] + [tuple(s) for n in (1, 2, 3) for s in itertools.combinations(LABELS, n)]
SPECDIR = HERE / "specs"
G: dict = {}

_orig_build = engine.build_signals
_CUR: dict = {"sig": None}


def _patched(spec, df):
    return _CUR["sig"] if _CUR["sig"] is not None else _orig_build(spec, df)


engine.build_signals = _patched


def spec_files() -> dict[tuple[str, str], Path]:
    SPECDIR.mkdir(exist_ok=True)
    out = {}
    for rule, stem in RULES.items():
        base = yaml.safe_load((C.ROOT / "strategies" / f"{stem}.yaml").read_text())
        out[(rule, "U")] = C.ROOT / "strategies" / f"{stem}.yaml"
        for v, edit in VARIANTS[rule].items():
            d = copy.deepcopy(base)
            d["exit"] = {**d["exit"], **edit}
            p = SPECDIR / f"{stem}-{v}.yaml"
            p.write_text(yaml.safe_dump(d, sort_keys=False))
            out[(rule, v)] = p
    return out


def init() -> None:
    G["specs"] = {k: load_spec(p) for k, p in spec_files().items()}
    G["lab"] = C.spy_label()
    G["rules"] = pumps.filter_rules("us", 1)


def work(sym: str) -> list[pd.DataFrame]:
    df = pd.read_parquet(BARS / f"NASDAQ-{sym}_1d.parquet")[["open", "high", "low", "close", "volume"]]
    df.attrs["symbol"] = f"NASDAQ:{sym}"
    if len(df) < batch.MIN_BARS:
        return []
    cap, soft = batch.MODES["swing"]["cap_days"], batch.MODES["swing"]["soft_days"]
    days = pd.DatetimeIndex(df.index).tz_convert(None).normalize()
    labname = G["lab"].reindex(days).fillna("none").to_numpy()
    out = []
    for (rule, var), spec in G["specs"].items():
        ss = batch.stock_spec(spec, "swing", f"NASDAQ:{sym}", cap, G["rules"], soft)
        _CUR["sig"] = None
        sig = _orig_build(ss, df)
        le = sig["long_entry"].to_numpy(bool)
        for sub in SUBSETS:
            m = np.ones(len(df), bool) if sub == ("all",) else np.isin(labname, sub)
            if not (m & le).any():
                continue
            s2 = sig.copy()
            s2["long_entry"] = le & m
            for k in (1.0, 2.0):
                _CUR["sig"] = s2
                try:
                    costs = engine.Costs.from_spec(ss)
                    res = engine.run(ss, df, f"NASDAQ:{sym}", costs=costs.scaled(k) if k != 1.0 else costs)
                finally:
                    _CUR["sig"] = None
                t = res.trades
                if t.empty:
                    continue
                gi = df.index.get_indexer(t["entry_time"])
                cost = (t["entry"] * t["qty"]).abs()
                t = t.assign(pct=100 * t["pnl"] / cost.where(cost > 0))
                t = t[["entry_time", "exit_time", "entry", "exit", "stop", "qty", "pnl", "r", "bars", "reason", "pct"]].copy()
                t["sig_day"] = days[gi - 1]
                t["regime"] = labname[gi - 1]
                t["sym"], t["rule"], t["variant"], t["gate"], t["k"] = sym, rule, var, "+".join(sub), k
                out.append(t)
    return out


if __name__ == "__main__":
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    syms = [s.split(":")[1] for s, _ in batch.universe_rows("ndx100")]
    if limit:
        syms = syms[:limit]
    t0 = time.time()
    print("stocks", len(syms), flush=True)
    with Pool(7, initializer=init) as p:
        res = p.map(work, syms, chunksize=2)
    allt = pd.concat([t for r in res for t in r], ignore_index=True)
    suffix = f"_test{limit}" if limit else ""
    allt.to_pickle(C.OUT / f"us_trades{suffix}.pkl")
    print("rows", len(allt), f"{time.time() - t0:.0f}s", flush=True)
