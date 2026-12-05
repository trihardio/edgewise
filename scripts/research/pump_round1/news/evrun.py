"""Event harness: one engine run per event on a bar frame around the announcement (real engine, crypto costs, 1x/2x).

Harness-only DSL input `ev_k()` (patched into expr.build_functions of THIS process, like round 7's listing_age): the number
of bars since the last bar that opened at or before the announcement time (0 on that bar), NaN before it. Rule `ev_k() == D`
fires at that bar's close, so the engine enters at the open of bar D+1 after it: D=0 is the first bar that opens after
the release time (closed-bar rule). The frame holds the event's bars only (up to 250 before, hold + 40 after; a delisted
perp's frame ends at its last real bar), so one event is at most one trade. Real perp funding is added as `r_real`.
"""
import dataclasses, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
from edgewise.backtest import batch, engine
from edgewise.strategies import expr
from edgewise.strategies.spec import load_spec

_orig = expr.build_functions

def _build(df):
    f = _orig(df)
    t = df.attrs.get("ev_time")

    def ev_k():
        if t is None:
            return pd.Series(np.nan, index=df.index)
        pos = int(df.index.searchsorted(pd.Timestamp(t), side="right")) - 1   # last bar opened at or before the release
        k = np.arange(len(df)) - pos
        return pd.Series(np.where(k >= 0, k, np.nan), index=df.index)
    f["ev_k"] = ev_k
    return f

expr.build_functions = _build
SPECDIR = L.OUT / "specs"; SPECDIR.mkdir(exist_ok=True, parents=True)
_FUND, _BARS = {}, {}

def bars(sym):
    if sym not in _BARS:
        d = L.load_perp(sym, "1h")
        _BARS[sym] = None if d is None else d[["open", "high", "low", "close", "volume"]]
    return _BARS[sym]

def fund(sym):
    if sym not in _FUND:
        _FUND[sym] = L.funding(sym)
    return _FUND[sym]

def spec_dict(cell):
    """cell: side, d (delay bars), H (hold bars), S (stop %), E in E1|E2|E3. Returns the DSL spec as a dict."""
    side, d, H, S, E = cell["side"], cell["d"], cell["H"], cell["S"], cell["E"]
    rules = {"rules": [f"ev_k() == {d}"]}
    ex = {"stop": {"type": "percent", "value": S}, "time_stop_bars": H}
    if E in ("E1", "E2"):
        ex["target"] = {"type": "rr", "value": 2}
    else:
        ex["target"] = {"type": "none"}
        ex["manage"] = {"trail": {"length": 14, "mult": 3, "after_r": 1}}
    if E == "E2":
        ex["manage"] = {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1, "lock": [{"at_r": 2, "to_r": 1}]}
    return {"name": cell["id"], "summary": f"news event {cell['set']} {side} d{d} H{H} S{S} {E}", "status": "idea", "kind": "intraday",
            "market": "crypto", "crypto_tier": "alts", "symbols": ["BINANCE:BTCUSDT"], "timeframe": "1h", "start": "2018-01-01",
            "end": None, "indicators": {}, "long": rules if side == "long" else None, "short": rules if side == "short" else None,
            "exit": ex, "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 20}, "costs": "market"}

_SPECS = {}
def spec_for(cell):
    if cell["id"] not in _SPECS:
        p = SPECDIR / f"{cell['id']}.yaml"
        p.write_text(yaml.safe_dump(spec_dict(cell), sort_keys=False, width=120))
        _SPECS[cell["id"]] = load_spec(str(p))
    return _SPECS[cell["id"]]

def frame(perp, t_known, cell):
    """Bars around the event; None when the perp has no bar before the release or no bar to enter on."""
    L.assert_event_ok(t_known)
    b = bars(perp)
    if b is None:
        return None
    t = pd.Timestamp(t_known)
    pos = int(b.index.searchsorted(t, side="right"))           # first bar that opens after the release
    if pos < 30 or pos + cell["d"] + 2 > len(b):
        return None
    lo, hi = max(0, pos - 250), min(len(b), pos + cell["d"] + cell["H"] + 40)
    f = b.iloc[lo:hi].copy()
    # an event whose hold would run into the cut (the file's last bar is the cut's) is dropped: no bar >= CUT is ever used
    if pos + cell["d"] + cell["H"] + 2 > len(b) and b.index[-1] >= L.CUT - pd.Timedelta("2h"):
        return None
    f.attrs["symbol"] = f"BINANCE:{perp}"
    f.attrs["ev_time"] = t
    return f

def real_funding_adj(trade, perp):
    """Funding charged by the engine is flat 0.01%/8h (both sides); replace it by the coin's real settlements."""
    fr = fund(perp)
    risk = abs(trade["qty"] * (trade["entry"] - trade["stop"]))
    if fr is None or risk <= 0:
        return trade["r"], False
    s = fr[(fr.index > trade["entry_time"]) & (fr.index <= trade["exit_time"])].sum()
    real = trade["qty"] * trade["entry"] * s * (1 if trade["side"] == "long" else -1)
    return trade["r"] + (trade["funding"] - real) / risk, True

def run_event(ev, cell, x2=False):
    f = frame(ev["perp"], ev["t_known"], cell)
    if f is None:
        return None
    sym = f"BINANCE:{ev['perp']}"
    s = batch.stock_spec(spec_for(cell), "intraday", sym, None, None, None)
    res = engine.run(s, f, sym)
    if x2:
        res = engine.run(s, f, sym, costs=res.costs.scaled(2.0))
    t = res.trades
    if t.empty:
        return None
    x = t.iloc[0].to_dict()           # one event, one trade (frame holds one signal bar)
    x["r_real"], x["has_fund"] = real_funding_adj(x, ev["perp"])
    x.update(symbol=ev["perp"], ticker=ev["ticker"], t_known=ev["t_known"], kind=ev["kind"], x2=x2, cell=cell["id"])
    return x
