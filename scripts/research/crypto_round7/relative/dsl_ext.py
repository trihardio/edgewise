"""Research-only DSL extension for real-engine runs of round 7 relative finalists (never in src/):
  pair("ETHUSDT", expr)   `expr` evaluated on the partner coin's Binance spot bars of the same bar size, read at each bar's
                          close from the partner bar stamped at or before it (same stamp on daily bars, no lookahead).
                          NaN on every bar when this coin IS the partner (a coin has no ratio to itself), NaN before the
                          partner has bars. Partner bars come through lib.load (cut at 2024-07-01).
Import after lib (it patches expr.build_functions; fork workers inherit it).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.strategies import expr  # noqa: E402

_orig = expr.build_functions
_PARTNER: dict[tuple[str, str], pd.DataFrame | None] = {}


def _pair(df: pd.DataFrame, sym: str, e: str) -> pd.Series:
    me = str(df.attrs.get("symbol") or "").upper().split(":")[-1]
    if me == sym.upper():
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    tf = {pd.Timedelta("1D"): "1d", pd.Timedelta("4h"): "4h", pd.Timedelta("1h"): "1h"}[step]
    key = (sym.upper(), tf)
    if key not in _PARTNER:
        b = lib.load(sym.upper(), tf)
        _PARTNER[key] = None if b is None else b[["open", "high", "low", "close", "volume"]].copy()
    b = _PARTNER[key]
    if b is None:
        return pd.Series(np.nan, index=df.index)
    b = b.copy()
    b.attrs["symbol"] = f"BINANCE:{sym.upper()}"
    val = expr.Evaluator(b).eval(e)
    val = val if isinstance(val, pd.Series) else pd.Series(val, index=b.index)
    return val.reindex(df.index, method="ffill")


def build_functions(df: pd.DataFrame):
    f = _orig(df)
    f["pair"] = lambda sym, e: _pair(df, str(sym), str(e))
    return f


expr.build_functions = build_functions


# ── basket("close", n): equal-weight daily-rebalanced index of the month's point-in-time top-n (spot volume) coins, the coin
# itself excluded, needs >= 5 peers with a return that day; the level starts at 1 on the first date (only ratios and changes of
# it mean anything). Built with the same code as the search panel (panel.basket_matrix) so the engine run reads the same numbers.
_BASK: dict = {}


def _basket_tables():
    if not _BASK:
        import panel as PN
        syms = sorted({s for v in lib.members("top250").values() for s in v}
                      | {s for v in lib.perp_flags().values() for s in v if lib.load(s) is not None} | {"BTCUSDT", "ETHUSDT"})
        cols, closes = [], {}
        for s in syms:
            d = lib.load(s)
            if d is None or d.empty:
                continue
            for k, seg in enumerate(lib.r2.segments(d[["open", "high", "low", "close", "volume"]].join(d["quote_volume"]), "1d")):
                cols.append(f"{s}#{k}")
                closes[f"{s}#{k}"] = seg["close"]
        cal = pd.date_range(min(c.index.min() for c in closes.values()), max(c.index.max() for c in closes.values()), freq="D")
        Cw = pd.DataFrame({c: closes[c].reindex(cal) for c in cols}, index=cal)
        Lc = np.log(Cw)
        mem = lib.members("top40")
        _BASK["cols"] = cols
        _BASK["Cw"] = Cw
        for n in (20, 40):
            _BASK[n] = np.exp(PN.basket_matrix(Lc, mem, cols, n))
    return _BASK


def _basket(df: pd.DataFrame, e: str, n: int) -> pd.Series:
    if e != "close":
        raise expr.ExprError("basket() takes \"close\" only")
    t = _basket_tables()
    sym = str(df.attrs.get("symbol") or "").upper().split(":")[-1]
    mid = df.index[len(df) // 2]
    col = next((c for c in t["cols"] if c.split("#")[0] == sym and pd.notna(t["Cw"].at[mid, c]) if mid in t["Cw"].index), None)
    if col is None or int(n) not in (20, 40):
        return pd.Series(np.nan, index=df.index)
    return t[int(n)][col].reindex(df.index)


_build_prev = expr.build_functions


def build_functions2(df: pd.DataFrame):
    f = _build_prev(df)
    f["basket"] = lambda e, n: _basket(df, str(e), int(n))
    return f


expr.build_functions = build_functions2
