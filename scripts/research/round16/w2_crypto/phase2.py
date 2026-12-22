"""Phase 2 entry points for W2's best candidates (none passed; see report.md "For phase 2").

    run_f1(params, bars_by_symbol, start, end, funding_by_symbol=None, regimes=None, k=1.0) -> trades DataFrame
    run_f4(params, bars_by_symbol, start, end, funding_by_symbol=None, regimes=None, k=1.0) -> trades DataFrame

bars_by_symbol: {symbol: 1m bars DataFrame, UTC DatetimeIndex (bar open time), columns open high low close
quote_volume}. Include the warm-up before `start` (F1: params["look"] + 1 days; F4: 8 days). Trades are kept when
their decision time is in [start, end). funding_by_symbol: {symbol: rate Series, UTC index of settlement stamps};
missing = no funding charged (say so). regimes: the frame of f1lib.regimes() (columns regime, fast, UTC daily index);
None = every day "none" (regime gates then exclude everything, so leave gates None). Slippage per side:
params["slip"] (default 2 bps, majors) or params["slip_by_symbol"][symbol]. Parameter files: params/*.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import f1lib
from f1lib import Coin, Ver, frame, run_coin

HERE = Path(__file__).resolve().parent


def _slip(params: dict, sym: str) -> float:
    return float((params.get("slip_by_symbol") or {}).get(sym, params.get("slip", f1lib.SLIP)))


def run_f1(params: dict, bars_by_symbol: dict, start, end, funding_by_symbol: dict | None = None,
           regimes: pd.DataFrame | None = None, k: float = 1.0) -> pd.DataFrame:
    p = {kk: v for kk, v in params.items() if kk in Ver.__dataclass_fields__}
    for kk in ("sides", "regimes", "fast_ok"):
        if p.get(kk) is not None:
            p[kk] = tuple(p[kk])
    v = Ver(**p)
    dows = params.get("weekdays")          # optional day-of-week gate (0 = Monday), V14
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    out = []
    for sym, df in bars_by_symbol.items():
        cn = Coin(sym, df, (funding_by_symbol or {}).get(sym), regimes, slip=_slip(params, sym))
        days = np.arange(cn.ndays)
        dd = cn.days
        keep = (dd >= start.floor("D")) & (dd < end)
        if dows is not None:
            keep &= np.isin(dd.day_of_week, dows)
        t = frame(run_coin(cn, v, k, days=days[keep]), cn.t0)
        if not t.empty:
            t = t[(t.time >= start) & (t.time < end)]
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def run_f4(params: dict, bars_by_symbol: dict, start, end, funding_by_symbol: dict | None = None,
           regimes: pd.DataFrame | None = None, k: float = 1.0) -> pd.DataFrame:
    """F4 with FIXED scale weights params["w"] (the design fit on BTC, so coins without pre-2023 data can run).
    Tick for the limit version: params["tick_by_symbol"][sym], else 1e-5 x the median close (stated)."""
    import f4
    w1 = f4.w1
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    out = []
    old = w1.SLIP
    try:
        for sym, df in bars_by_symbol.items():
            cn = Coin(sym, df, (funding_by_symbol or {}).get(sym), regimes, slip=_slip(params, sym))
            f4.TICK[sym] = float((params.get("tick_by_symbol") or {}).get(sym, 1e-5 * float(np.median(cn.c))))
            b = f4.Adapter(cn)
            sig = f4.signals(cn, w=np.asarray(params["w"], float))
            e = f4.plan(sig, params["version"], b.m0)
            e = e[(e.time >= start) & (e.time < end)]
            w1.SLIP = _slip(params, sym)
            t = f4.run_v(b, e, k) if len(e) else pd.DataFrame()
            if not t.empty:
                out.append(t)
    finally:
        w1.SLIP = old
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def load_params(name: str) -> dict:
    return json.loads((HERE / "params" / f"{name}.json").read_text(encoding="utf-8"))
