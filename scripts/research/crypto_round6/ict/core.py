"""ICT search, round 6: shared pieces. Features are DSL expressions evaluated by the app's own Evaluator on perp bars
< 2024-07-01 (data.py guard), cached per coin and bar size. Trades come from `edgewise.backtest.engine.run`
with costs from `batch.stock_spec` (config/markets.yaml: BTC/ETH majors, every other coin alts, perp fee, funding).
"""

from __future__ import annotations

import copy
import dataclasses
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data as D  # noqa: E402

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import expr  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

OUT = D.ROOT / "data" / "results" / "research" / "crypto_round6" / "ict"
FEAT = OUT / "features"
ST = D.ROOT / "strategies"
PRICE = ["open", "high", "low", "close", "volume", "taker"]
_BTC: dict[str, pd.DataFrame] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _BTC:
        b = D.bars("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT.P"
        _BTC[tf] = b
    b = _BTC[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


expr._btc_bars = _btc_bars


def feature_exprs(tf: str) -> dict[str, str]:
    """name -> DSL expression. Every expression is one the app's DSL runs today (no new function)."""
    d200, d50, h24 = ("4800", "1200", "24") if tf == "1h" else ("1200", "300", "6")
    e: dict[str, str] = {"atr": "atr(14)", "atrp": "atr(14) / close * 100",
                         "sw_pdl": "low < pdl() and close > pdl()", "sw_pdh": "high > pdh() and close < pdh()", "rsi14": "rsi(close, 14)", "rvol": "rvol(20)",
                         "taker1": "taker(1)", "taker3": "taker(3)", "taker6": "taker(6)",
                         "rpos50": "range_pos(50)", "rpos100": "range_pos(100)",
                         "fib_up": "fib_retrace(5)", "fib_dn": "fib_retrace(5, 'down')",
                         "disc": "discount(50)", "prem": "premium(50)",
                         "ob_bull": "in_ob_bull(3)", "fvg_bull": "in_fvg_bull(20)", "dem": "in_demand()",
                         "ob_bear": "in_ob_bear(3)", "fvg_bear": "in_fvg_bear(20)", "sup": "in_supply()",
                         "e50": "close / ema(close, 50) - 1", "e200": "close / ema(close, 200) - 1",
                         "e200_slope": f"ema(close, 200) / prev(ema(close, 200), {h24}) - 1",
                         "btc_e200": "btc('close / ema(close, 200) - 1')",
                         "btc_d50": f"btc('close / sma(close, {d50}) - 1')",
                         "btc_d200": f"btc('close / sma(close, {d200}) - 1')",
                         "btc_roc": f"btc('roc(close, {h24})')",
                         "btc_rsi": "btc('rsi(close, 14)')"}
    for n in (2, 3, 5):
        e[f"swl{n}"], e[f"swh{n}"] = f"sweep_low({n})", f"sweep_high({n})"
    for r in (1, 2, 3):
        e[f"cb{r}"], e[f"cs{r}"] = f"cisd_bull({r})", f"cisd_bear({r})"
    for z in ("london", "ny_am", "ny_pm", "asia", "silver_bullet_am"):
        e[f"ses_{z}"] = f"session('{z}')"
    return e


def build_features(sym: str, tf: str, force: bool = False) -> pd.DataFrame | None:
    f = FEAT / tf / f"{sym}.parquet"
    if f.exists() and not force:
        return pd.read_parquet(f)
    df = D.bars(sym, tf)
    if df is None or len(df) < 600:
        return None
    df = df[PRICE + ["quote_volume"]].copy()
    df.attrs["symbol"] = f"BINANCE:{sym}.P"
    ev = expr.Evaluator(df)
    out = df[PRICE].copy()
    for k, x in feature_exprs(tf).items():
        v = ev.eval(x)
        v = v if isinstance(v, pd.Series) else pd.Series(v, index=df.index)
        out[k] = v.astype(np.uint8) if v.dtype == bool else v.astype(np.float32)
    for n in (4, 6, 12, 24, 48):
        out[f"lo{n}"], out[f"hi{n}"] = df["low"].rolling(n).min(), df["high"].rolling(n).max()
    assert out.index.max() < D.HOLD
    f.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(f)
    return out


def load_features(sym: str, tf: str) -> pd.DataFrame | None:
    f = FEAT / tf / f"{sym}.parquet"
    if not f.exists():
        return None
    df = pd.read_parquet(f)
    assert df.index.max() < D.HOLD, "holdout bar in the feature cache"
    return df


# ── running the engine ───────────────────────────────────────────────────────────────────────────────────────
_SPEC = load_spec(str(ST / "ict-sweep-cisd-poi-v2.yaml"))   # carrier spec: the real spec path, exits overwritten below


def make_spec(sym: str, tf: str, exit_: dict, risk_pct: float = 0.5):
    name = f"BINANCE:{sym}.P"
    base = dataclasses.replace(_SPEC, timeframe=tf)
    s = batch.stock_spec(base, "intraday", name, None, None, None)
    return dataclasses.replace(s, exit=exit_, risk={**s.risk, "risk_per_trade_pct": risk_pct})


def exit_dict(rr: float, tstop: int, manage: dict | None = None) -> dict:
    d = {"stop": {"type": "expr", "value": "close"}, "target": {"type": "rr", "value": rr}, "time_stop_bars": int(tstop)}
    if manage:
        d["manage"] = copy.deepcopy(manage)
    return d


def _sig(n: int, le, se, sdl, sds, score=None) -> pd.DataFrame:
    z = np.zeros(n)
    return pd.DataFrame({"long_entry": le, "short_entry": se, "exit_long": False, "exit_short": False,
                         "early_long": False, "early_short": False, "stop_dist": sdl, "stop_dist_short": sds,
                         "long_score": z if score is None else score, "short_score": z if score is None else score})


def windows(entry: np.ndarray, tstop: int) -> np.ndarray:
    """Bars the engine needs around each entry signal: the signal bar to the time stop plus 2 (the engine enters at the next
    open and leaves at a time stop at the open after `tstop` bars). Overlaps merge."""
    idx = np.flatnonzero(entry)
    if idx.size == 0:
        return idx
    keep = np.zeros(len(entry), bool)
    n = len(entry)
    for i in idx:
        keep[i: min(n, i + tstop + 3)] = True
    return np.flatnonzero(keep)


def run_trades(sym: str, tf: str, price: pd.DataFrame, le: np.ndarray, se: np.ndarray, sdl: np.ndarray, sds: np.ndarray,
               exit_: dict, x2: bool = False, compress: bool = True, risk_pct: float = 0.5) -> pd.DataFrame:
    """Engine trades for one coin. `compress` runs the engine on the windows around the entry signals only (identical
    trades; checked by `check_compress` on sample versions), which is the speed-up that makes a big search possible."""
    le, se = np.asarray(le, bool), np.asarray(se, bool)
    n = len(price)
    if compress:
        ix = windows(le | se, int(exit_["time_stop_bars"]))
        if ix.size == 0:
            return pd.DataFrame()
    else:
        ix = np.arange(n)
    df = price.iloc[ix][["open", "high", "low", "close", "volume"]].copy()
    name = f"BINANCE:{sym}.P"
    df.attrs["symbol"] = name
    sg = _sig(len(ix), le[ix], se[ix], sdl[ix], sds[ix])
    sp = make_spec(sym, tf, exit_, risk_pct)
    c = engine.Costs.from_spec(sp)
    engine.build_signals = lambda _s, _d, g=sg: g
    t = engine.run(sp, df, name, costs=c.scaled(2.0) if x2 else c).trades
    if not t.empty:
        t = t.copy()
        t["symbol"], t["x2"] = sym, x2
    return t


def stats(r: np.ndarray, days: np.ndarray | None = None) -> dict:
    n = len(r)
    if n == 0:
        return {"n": 0}
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    o = {"n": n, "mean_r": float(r.mean()), "win": float((r > 0).mean()), "pf": float(w / l) if l > 0 else float("inf")}
    return o


def day_t(t: pd.DataFrame) -> tuple[float, int]:
    """t-statistic of the mean R by entry day (one number per UTC day) and the number of entry days."""
    if t.empty:
        return 0.0, 0
    g = t.groupby(t["entry_time"].dt.floor("D"))["r"].mean()
    if len(g) < 3 or g.std(ddof=1) == 0:
        return 0.0, len(g)
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), len(g)


def cluster_t(t: pd.DataFrame) -> float:
    """t of the pooled mean R with errors clustered by entry day (trades on one day are not independent): the mean R of all
    trades over its day-clustered standard error. Positive only when the pooled mean R is positive."""
    if t.empty:
        return 0.0
    r = t["r"].to_numpy(float)
    d = t["entry_time"].dt.floor("D").to_numpy()
    n, m = len(r), r.mean()
    _, inv = np.unique(d, return_inverse=True)
    s = np.bincount(inv, weights=r - m)
    se = np.sqrt((s ** 2).sum()) / n
    return float(m / se) if se > 0 else 0.0
