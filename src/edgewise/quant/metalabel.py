"""Meta-labeling: a second model that says whether to take a primary strategy's signal.

López de Prado, *Advances in Financial Machine Learning* (2018), chapter 3: the primary rule picks the side, a small
second model learns from what was known at the signal whether that trade will make money, and a take/skip threshold
trades recall for precision. Vault: [[Triple Barrier and Meta-Labeling]]. Market-agnostic: any trade list with signal
and exit times and an outcome works (built for IDX round 12, 2026-12-10; the crypto rounds may reuse it).

Pieces
- labels: `labels_from_r` (the strategy's own exits are the barriers: 1 when the net R is above 0) and
  `triple_barrier` (first touch of a take, stop or time barrier on a bar path).
- cross-validation: `purged_kfold` and `walk_forward` drop every training trade whose outcome was not known when the
  test window starts (purging) and the trades that start just after a test block (embargo).
- model: `fit_logistic` (L2 penalty, Newton steps, intercept not penalised), `choose_lambda` (purged k-fold, mean log
  loss), `train` (clip, scale, fit, threshold), `predict`, `brier`, `calibration`.
- features at the signal bar: `bar_features` (one symbol's bars plus an optional benchmark close and breadth; every
  value uses bars up to that bar only), `sector_ranks`; `apply_at_entry` scores one setup with a saved model.

Model file (JSON, `config/metalabel/<market>.json`), written by `save`, read by `load`:
  version      str    "<market>-<YYYY-MM-DD>", new on every refit
  market       str    "idx", "crypto", ...
  created      str    ISO date of the fit
  label        str    what y = 1 means
  design       dict   {"from": first signal date, "to": last signal date, "trades": n, "positives": n}
  strategies   list   strategy ids in one-hot order (a signal of any other strategy gets no probability)
  features     list   numeric feature names, in order
  clip_lo      list   per numeric feature: lower clip bound (training 1st percentile)
  clip_hi      list   per numeric feature: upper clip bound (training 99th percentile)
  mean, scale  list   per numeric feature: training mean and standard deviation after clipping (scale 1 when 0)
  coef         list   the numeric features' coefficients, then one per strategy (standardised units)
  intercept    float
  lambda       float  the L2 penalty chosen by purged cross-validation
  threshold    float  take when p >= threshold
  keep_share   float  share of training trades at or above the threshold (out-of-fold predictions)
  evidence     str    where the walk-forward test that justifies the file is written up
A missing or non-finite feature at apply time is set to the training mean (0 after scaling) and named in `missing`.
"""
from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.ta import indicators as ind

GRID = (0.1, 1.0, 10.0, 100.0, 1000.0)
STOCK = ("log_rvol", "atr_pct", "atr_rank", "dist_ma200", "dist_high250", "roc5", "roc20", "roc60", "roc252",
         "log_value20", "rsi14")
MARKET = ("breadth50", "breadth200", "bench_trend", "bench_roc20", "rs60")
FLAGS = ("trend", "structure", "volume", "level", "relative_strength", "volatility")  # hunt.confirmations
FEATURES = (*STOCK, *(f"f_{k}" for k in FLAGS), *MARKET, "sector_rank")


# ── labels ───────────────────────────────────────────────────
def labels_from_r(r: Sequence[float], min_r: float = 0.0) -> np.ndarray:
    """1 when a trade's net R is above `min_r`: the strategy's own stop, exit rule and time stop are the barriers."""
    return (np.asarray(r, dtype=float) > min_r).astype(int)


def triple_barrier(high: np.ndarray, low: np.ndarray, start: int, take: float, stop: float, horizon: int,
                   side: int = 1) -> tuple[int, int]:
    """First barrier touched on bars start .. start + horizon - 1: (+1 take, -1 stop, 0 time) and that bar.
    A bar that touches both counts as the stop (the worst case, as the engine does)."""
    end = min(start + int(horizon), len(high))
    for i in range(start, end):
        hit_stop = low[i] <= stop if side == 1 else high[i] >= stop
        if hit_stop:
            return -1, i
        if (high[i] >= take) if side == 1 else (low[i] <= take):
            return 1, i
    return 0, max(start, end - 1)


# ── cross-validation without leakage ─────────────────────────
def purged_kfold(t0: Sequence[float], t1: Sequence[float], k: int = 5,
                 embargo: float = 0.0) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """k contiguous test blocks in signal-time order. A training sample is dropped when its [t0, t1] (signal to exit)
    overlaps the block's [first signal, last exit] (purging) or starts within `embargo` after it (embargo)."""
    a, b = np.asarray(t0, dtype=float), np.asarray(t1, dtype=float)
    for block in np.array_split(np.argsort(a, kind="stable"), k):
        if not len(block):
            continue
        lo, hi = a[block].min(), b[block].max()
        out = (b >= lo) & (a <= hi + embargo)
        out[block] = True
        yield np.flatnonzero(~out), np.sort(block)


def walk_forward(t0: Sequence[float], t1: Sequence[float], bounds: Sequence[float],
                 embargo: float = 0.0) -> Iterator[tuple[float, np.ndarray, np.ndarray]]:
    """For each test window [bounds[j], bounds[j+1]) of signal times: (start, train, test). Train = samples whose exit
    was known `embargo` before the window opened; test = samples signalled inside it."""
    a, b = np.asarray(t0, dtype=float), np.asarray(t1, dtype=float)
    for lo, hi in pairwise(bounds):
        yield lo, np.flatnonzero(b < lo - embargo), np.flatnonzero((a >= lo) & (a < hi))


# ── the model ────────────────────────────────────────────────
def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -35, 35)))


def fit_logistic(X: np.ndarray, y: np.ndarray, lam: float = 1.0, iters: int = 100,
                 tol: float = 1e-9) -> tuple[np.ndarray, float]:
    """L2 logistic regression: minimise -loglik + lam/2 * |w|^2 (intercept free) by Newton steps. (coef, intercept)."""
    n, d = X.shape
    A = np.column_stack([np.ones(n), X])
    pen = np.full(d + 1, float(lam))
    pen[0] = 0.0
    w = np.zeros(d + 1)
    m = float(np.clip(np.mean(y), 1e-6, 1 - 1e-6))
    w[0] = np.log(m / (1 - m))
    for _ in range(iters):
        p = _sigmoid(A @ w)
        g = A.T @ (p - y) + pen * w
        H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(pen) + 1e-9 * np.eye(d + 1)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < tol:
            break
    return w[1:], float(w[0])


def prep_fit(X: np.ndarray) -> dict[str, np.ndarray]:
    """Clip bounds (1st/99th percentiles), then mean and standard deviation, from training rows only."""
    with np.errstate(all="ignore"):
        lo = np.nanpercentile(X, 1, axis=0) if len(X) else np.full(X.shape[1], -np.inf)
        hi = np.nanpercentile(X, 99, axis=0) if len(X) else np.full(X.shape[1], np.inf)
    lo, hi = np.where(np.isfinite(lo), lo, -np.inf), np.where(np.isfinite(hi), hi, np.inf)
    Xc = np.clip(X, lo, hi)
    with np.errstate(all="ignore"):
        mean, sd = np.nanmean(Xc, axis=0), np.nanstd(Xc, axis=0)
    mean = np.where(np.isfinite(mean), mean, 0.0)
    sd = np.where(np.isfinite(sd) & (sd > 0), sd, 1.0)
    return {"lo": lo, "hi": hi, "mean": mean, "sd": sd}


def prep_apply(X: np.ndarray, p: dict[str, np.ndarray]) -> np.ndarray:
    Z = (np.clip(X, p["lo"], p["hi"]) - p["mean"]) / p["sd"]
    return np.where(np.isfinite(Z), Z, 0.0)


def onehot(names: Sequence[str], levels: Sequence[str]) -> np.ndarray:
    at = {s: i for i, s in enumerate(levels)}
    out = np.zeros((len(names), len(levels)))
    for r, s in enumerate(names):
        if s in at:
            out[r, at[s]] = 1.0
    return out


def _design(X: np.ndarray, S: Sequence[str], levels: Sequence[str], p: dict[str, np.ndarray]) -> np.ndarray:
    return np.column_stack([prep_apply(X, p), onehot(S, levels)]) if levels else prep_apply(X, p)


def fit_predict(Xtr: np.ndarray, ytr: np.ndarray, Str: Sequence[str], Xte: np.ndarray, Ste: Sequence[str],
                levels: Sequence[str], lam: float) -> np.ndarray:
    """Fit on the training rows (their own clip and scale) and return the test rows' probabilities."""
    p = prep_fit(Xtr)
    coef, b = fit_logistic(_design(Xtr, Str, levels, p), ytr, lam)
    return _sigmoid(_design(Xte, Ste, levels, p) @ coef + b)


def log_loss(p: np.ndarray, y: np.ndarray) -> float:
    q = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)))


def brier(p: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def choose_lambda(X: np.ndarray, y: np.ndarray, S: Sequence[str], t0: Sequence[float], t1: Sequence[float],
                  levels: Sequence[str], grid: Sequence[float] = GRID, k: int = 5,
                  embargo: float = 0.0) -> tuple[float, np.ndarray, dict[float, float]]:
    """The penalty with the lowest out-of-fold log loss under purged k-fold, its out-of-fold probabilities (NaN for
    a sample no fold could predict) and the loss of every penalty tried."""
    S = np.asarray(S)
    folds = [(tr, te) for tr, te in purged_kfold(t0, t1, k, embargo) if len(tr) and len(np.unique(y[tr])) == 2]
    best, best_oof, losses = None, np.full(len(y), np.nan), {}
    for lam in grid:
        oof = np.full(len(y), np.nan)
        for tr, te in folds:
            oof[te] = fit_predict(X[tr], y[tr], S[tr], X[te], S[te], levels, lam)
        ok = np.isfinite(oof)
        losses[lam] = log_loss(oof[ok], y[ok]) if ok.any() else float("inf")
        if best is None or losses[lam] < losses[best]:
            best, best_oof = lam, oof
    return float(best if best is not None else grid[0]), best_oof, losses


def train(X: np.ndarray, y: np.ndarray, S: Sequence[str], t0: Sequence[float], t1: Sequence[float],
          levels: Sequence[str], features: Sequence[str], keep: float = 0.6, grid: Sequence[float] = GRID,
          k: int = 5, embargo: float = 0.0) -> tuple[dict[str, Any], np.ndarray]:
    """Fit the model on every row (penalty by purged k-fold) and set the threshold so that `keep` of the out-of-fold
    predictions are at or above it. Returns (model dict without the descriptive keys, out-of-fold probabilities)."""
    lam, oof, losses = choose_lambda(X, y, S, t0, t1, levels, grid, k, embargo)
    p = prep_fit(X)
    coef, b = fit_logistic(_design(X, S, levels, p), y, lam)
    ok = oof[np.isfinite(oof)]
    tau = float(np.quantile(ok, 1 - keep)) if len(ok) else 0.5
    return ({"strategies": list(levels), "features": list(features), "clip_lo": p["lo"].tolist(),
             "clip_hi": p["hi"].tolist(), "mean": p["mean"].tolist(), "scale": p["sd"].tolist(),
             "coef": coef.tolist(), "intercept": b, "lambda": lam, "threshold": tau,
             "keep_share": float(np.mean(ok >= tau)) if len(ok) else None,
             "cv_log_loss": {str(k_): round(v, 5) for k_, v in losses.items()}}, oof)


def _prep(model: dict[str, Any]) -> dict[str, np.ndarray]:
    inf = float("inf")
    return {"lo": np.array([-inf if v is None else v for v in model["clip_lo"]], dtype=float),
            "hi": np.array([inf if v is None else v for v in model["clip_hi"]], dtype=float),
            "mean": np.asarray(model["mean"], dtype=float), "sd": np.asarray(model["scale"], dtype=float)}


def predict(model: dict[str, Any], X: np.ndarray, S: Sequence[str]) -> np.ndarray:
    Z = _design(np.asarray(X, dtype=float), S, model["strategies"], _prep(model))
    return _sigmoid(Z @ np.asarray(model["coef"], dtype=float) + float(model["intercept"]))


def calibration(p: np.ndarray, y: np.ndarray, bins: int = 10) -> list[dict[str, float]]:
    """Reliability by quantile bins of p: mean predicted against the observed share of y = 1."""
    p, y = np.asarray(p, dtype=float), np.asarray(y, dtype=float)
    edges = np.unique(np.quantile(p, np.linspace(0, 1, bins + 1)))
    out = []
    for lo, hi in pairwise(edges):
        m = (p >= lo) & ((p <= hi) if hi == edges[-1] else (p < hi))
        if m.any():
            out.append({"p_lo": float(lo), "p_hi": float(hi), "n": int(m.sum()), "predicted": float(p[m].mean()),
                        "observed": float(y[m].mean())})
    return out


# ── the file ─────────────────────────────────────────────────
def _clean(x: Any) -> Any:
    if isinstance(x, float):
        return None if not np.isfinite(x) else round(x, 8)
    if isinstance(x, list):
        return [_clean(v) for v in x]
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    return x


def save(model: dict[str, Any], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(_clean(model), indent=1) + "\n", encoding="utf-8")


def load(path: str | Path) -> dict[str, Any] | None:
    """The model file, or None when there is none (no model: the scan adds nothing)."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


# ── features at the signal bar ───────────────────────────────
def days(index: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    """Calendar days in `tz`; bars without a timezone are UTC (as data.breadth.for_bars reads them)."""
    stamps = index if index.tz is not None else index.tz_localize("UTC")
    return stamps.tz_convert(tz).normalize().tz_localize(None)


def bar_features(df: pd.DataFrame, bench: pd.Series | None = None, breadth50: pd.Series | None = None,
                 breadth200: pd.Series | None = None, tz: str = "Asia/Jakarta") -> pd.DataFrame:
    """The numeric features of every bar of one symbol's daily bars, each from that bar's close and earlier.
    `bench`: the benchmark's close on its own bars (IHSG for IDX); it is matched by calendar day, taking the last
    close on or before the bar's day. `breadth50/200`: already aligned to `df` (data.breadth.for_bars)."""
    c, v = df["close"].astype(float), df["volume"].astype(float)
    rvol = v / v.shift(1).rolling(20, min_periods=20).mean()
    atr_pct = 100 * ind.atr(df, 14) / c
    out = pd.DataFrame(index=df.index)
    out["log_rvol"] = np.log(rvol.clip(lower=0.05))
    out["atr_pct"] = atr_pct
    out["atr_rank"] = 100 * atr_pct.rolling(250, min_periods=250).rank(pct=True)
    out["dist_ma200"] = c / ind.sma(c, 200) - 1
    out["dist_high250"] = c / ind.highest(c, 250) - 1
    for n in (5, 20, 60, 252):
        out[f"roc{n}"] = c / c.shift(n) - 1
    out["log_value20"] = np.log10((c * v).rolling(20, min_periods=20).median().clip(lower=1.0))
    out["rsi14"] = ind.rsi(c, 14)
    out["breadth50"] = np.nan if breadth50 is None else breadth50.to_numpy(float)
    out["breadth200"] = np.nan if breadth200 is None else breadth200.to_numpy(float)
    if bench is not None and len(bench):
        b = bench.astype(float).copy()
        b.index = days(pd.DatetimeIndex(b.index), tz)
        b = b[~b.index.duplicated(keep="last")].sort_index()
        bf = pd.DataFrame({"trend": b / ind.sma(b, 200) - 1, "roc20": b / b.shift(20) - 1, "roc60": b / b.shift(60) - 1})
        pos = bf.index.searchsorted(days(df.index, tz), side="right") - 1  # last bench day on or before the bar's day
        got = bf.to_numpy()[np.maximum(pos, 0)]
        got[pos < 0] = np.nan
        out["bench_trend"], out["bench_roc20"] = got[:, 0], got[:, 1]
        out["rs60"] = out["roc60"].to_numpy() - got[:, 2]
    else:
        out["bench_trend"] = out["bench_roc20"] = out["rs60"] = np.nan
    return out


def sector_ranks(ret126: pd.DataFrame, liquid: pd.DataFrame, sector_of: dict[str, str],
                 min_members: int = 3) -> pd.DataFrame:
    """Per day and symbol: the rank of the symbol's sector by the equal-weight mean of its liquid members' 126-session
    returns, scaled to 0 (strongest) .. 1 (weakest). NaN when the sector is unknown or has fewer than `min_members`
    liquid members with a return that day (round 8's sector table). Columns are symbols ("IDX:BBRI" or "BBRI")."""
    sec = pd.Series({s: sector_of.get(str(s).split(":")[-1]) for s in ret126.columns})
    r = ret126.where(liquid.reindex_like(ret126).fillna(False).astype(bool))
    known = sec.dropna()
    if known.empty:
        return pd.DataFrame(np.nan, index=ret126.index, columns=ret126.columns)
    rt = r[known.index].T
    means = rt.groupby(known).mean().T
    counts = rt.notna().groupby(known).sum().T
    means = means.where(counts >= min_members)
    rk = means.rank(axis=1, ascending=False)
    n = means.notna().sum(axis=1)
    scaled = (rk - 1).div((n - 1).where(n > 1), axis=0)
    out = pd.DataFrame(np.nan, index=ret126.index, columns=ret126.columns)
    for s, g in known.items():
        out[s] = scaled[g].to_numpy()
    return out


def apply_at_entry(model: dict[str, Any], features: dict[str, Any], strategy: str) -> dict[str, Any] | None:
    """Score one setup: {p, take, threshold, version, missing}. None when the model does not cover the strategy."""
    if strategy not in model["strategies"]:
        return None
    names = model["features"]
    x = np.array([[float(features[f]) if features.get(f) is not None else np.nan for f in names]], dtype=float)
    p = float(predict(model, x, [strategy])[0])
    return {"p": round(p, 4), "take": bool(p >= float(model["threshold"])), "threshold": round(float(model["threshold"]), 4),
            "version": model.get("version"), "missing": [f for f, v in zip(names, x[0], strict=True) if not np.isfinite(v)]}
