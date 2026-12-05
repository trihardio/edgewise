"""Round 8 sector gate: a research-only DSL function `r8gate("KEY")` for the official engine, src/ left untouched.

expr.Evaluator exposes only open/high/low/close/volume and the functions of `expr.build_functions(df)`, so a rule cannot
name an extra dataframe column. Importing this module wraps `edgewise.strategies.expr.build_functions` in THIS process
so the function table also holds `r8gate(key)`: the bool gate of the bar's stock (df.attrs["symbol"], set by
load_ohlcv) from data/results/research/round8/sector-gate/gates.pkl (sector_table.py), read on the bar's Jakarta date,
False where the table has no value. The value of a session is computed from closes up to that session's close, so a
rule reading it at the signal bar sees nothing later (sector_table.py proves the table causal).

The harness runs stocks in spawn worker processes, which import the main script as `__mp_main__`: the main script must
import this module at top level so every worker has the function. A worker without it raises "unknown function", the
harness turns that into 0 trades, and the all-true check (gate T must give the parent's exact trades) would fail.
"""
from __future__ import annotations

import pickle
from functools import lru_cache

import pandas as pd

from edgewise.data.market import ROOT
from edgewise.strategies import expr

GATES = ROOT / "data" / "results" / "research" / "round8" / "sector-gate" / "gates.pkl"
TZ = "Asia/Jakarta"


@lru_cache(maxsize=1)
def _gates() -> dict[str, pd.DataFrame]:
    return pickle.loads(GATES.read_bytes())


def r8gate(df: pd.DataFrame, key: str) -> pd.Series:
    g = _gates()[str(key)]
    sym = str(df.attrs.get("symbol") or "")
    if sym not in g:
        return pd.Series(False, index=df.index)
    days = df.index.tz_convert(TZ).normalize().tz_localize(None)
    return pd.Series(g[sym].reindex(days).fillna(False).astype(bool).to_numpy(), index=df.index)


_plain = expr.build_functions


def _with_gate(df: pd.DataFrame) -> dict:
    f = _plain(df)
    f["r8gate"] = lambda key: r8gate(df, key)
    return f


if expr.build_functions.__name__ != "_with_gate":
    expr.build_functions = _with_gate
