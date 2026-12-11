"""Adaptive conformal correction of the brief's range bands (round 12; rules: scripts/research/brief_r12/PREREG.md).

A band [lo, hi] is built to hold a stated share of outcomes (80%, or 50% for the IHSG's inner band). Fitted on the
past, it drifts when volatility does: the live crypto hourly bands held 64% to 77% in their first week (D-179). This
module keeps the stated rate by widening a band after misses and narrowing it after hits, online, from outcomes that
are already known (no lookahead; delayed feedback for multi-hour horizons):

    score   s = max(lo - y_lo, y_hi - hi) / (hi - lo)       held  <=>  s <= q
    band    [lo - q (hi - lo), hi + q (hi - lo)]             q = 0 is the model's own band

`y_lo` is the outcome the lower edge bounds and `y_hi` the one the upper edge bounds: both the close for a close band,
the next low and the next high for the IHSG's "low and high both inside" band.

Methods (Angelopoulos, Candes and Tibshirani 2023; Gibbs and Candes 2021):
    qt   quantile tracking: after each known outcome q += eta x (miss - alpha)
    aci  adaptive conformal inference: alpha_t += gamma x (alpha - miss), q = the (1 - alpha_t) quantile of the last
         `window` known scores
Which one each band uses, and the state the history replay ended with, are in config/brief_conformal.json.
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "config" / "brief_conformal.json"
FLOOR = -0.45   # the adjusted band is never narrower than 10% of the model's
CEIL = 5.0      # nor wider than 11 times it: a guard against a broken feed, never reached on history
MIN_WINDOW = 20  # aci: fewer known scores than this and the band stays the model's


def scores(lo: Any, hi: Any, y_lo: Any, y_hi: Any | None = None) -> np.ndarray:
    """Normalised distance outside the band (<= 0 inside). NaN where an outcome is unknown or the band is empty."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    y_lo = np.asarray(y_lo, float)
    y_hi = y_lo if y_hi is None else np.asarray(y_hi, float)
    w = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(w > 0, np.maximum(lo - y_lo, y_hi - hi) / w, np.nan)


def adjust(lo: Any, hi: Any, q: Any) -> tuple[np.ndarray, np.ndarray]:
    lo, hi, q = np.asarray(lo, float), np.asarray(hi, float), np.asarray(q, float)
    w = hi - lo
    return lo - q * w, hi + q * w


def start_state(method: str, level: float) -> dict[str, Any]:
    return {"method": method, "level": level, "q": 0.0, "alpha_t": 1 - level, "window": [], "n": 0, "misses": 0}


def track(t: Any, known: Any, s: Any, level: float, method: str = "qt", param: float = 0.03, window: int = 500,
          state: dict[str, Any] | None = None, now: float | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """Replay the tracker over rows issued at times `t` (ascending) whose outcome is known at `known` (NaN or inf:
    not yet) with score `s`. Returns the q each row was issued with, and the state once every outcome known by `now`
    (default: the last issue time) is in. `state` continues an earlier replay (its `q` and `alpha_t`, and for aci the
    `window` of recent scores)."""
    t, known, s = np.asarray(t, float), np.asarray(known, float), np.asarray(s, float)
    n, alpha = len(t), 1 - level
    st = dict(state) if state else start_state(method, level)
    q, a_t, misses, seen = float(st["q"]), float(st["alpha_t"]), int(st.get("misses", 0)), int(st.get("n", 0))
    win: deque[float] = deque(st.get("window", [])[-window:], maxlen=window)
    usable = np.isfinite(known) & np.isfinite(s) & (known > t)  # an outcome is known only after its band was issued
    order = np.argsort(np.where(usable, known, np.inf), kind="stable")
    k, issued = 0, np.full(n, np.nan)

    def take(j: int) -> None:
        nonlocal q, a_t, misses, seen
        miss = float(s[j] > issued[j])
        misses, seen = misses + int(miss), seen + 1
        if method == "qt":
            q = float(np.clip(q + param * (miss - alpha), FLOOR, CEIL))
        else:
            a_t = float(np.clip(a_t + param * (alpha - miss), 0.005, 0.995))
            win.append(float(s[j]))
            q = float(np.clip(np.quantile(win, 1 - a_t), FLOOR, CEIL)) if len(win) >= MIN_WINDOW else 0.0

    for i in range(n):
        while k < n and usable[order[k]] and known[order[k]] <= t[i]:
            take(order[k])
            k += 1
        issued[i] = q
    end = (t[-1] if n else -np.inf) if now is None else now
    while k < n and usable[order[k]] and known[order[k]] <= end:
        take(order[k])
        k += 1
    out = {"method": method, "level": level, "q": q, "alpha_t": a_t, "n": seen, "misses": misses,
           "window": list(win) if method == "aci" else []}
    return issued, out


def held(lo: Any, hi: Any, y_lo: Any, y_hi: Any | None = None) -> np.ndarray:
    """1.0 inside, 0.0 outside, NaN unknown."""
    sc = scores(lo, hi, y_lo, y_hi)
    return np.where(np.isfinite(sc), (sc <= 0).astype(float), np.nan)


def wilson(k: float, n: float, z: float = 1.96) -> list[float] | None:
    """95% Wilson interval of a share k / n."""
    if n <= 0:
        return None
    p = k / n
    d = 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(mid - half), float(mid + half)]


# ── the stored choice and history state ──────────────────────────────────────────────────────────────────────────
def config() -> dict[str, Any]:
    """{band key: {method, param, window, level, state}}; empty when the study has not written it (bands then stay
    the model's own)."""
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def live(key: str, t: Any, known: Any, s: Any, now: float) -> dict[str, Any] | None:
    """The q for a band issued at `now`, from the stored history state replayed over the live rows. None when the band
    has no stored choice (it stays the model's). Also returns the live record of the model band and the adjusted one."""
    c = config().get(key)
    if not c:
        return None
    issued, st = track(t, known, s, c["level"], c["method"], c["param"], c.get("window", 500), c.get("state"), now)
    sc = np.asarray(s, float)
    done = np.isfinite(sc) & (np.asarray(known, float) <= now)
    model_in, adj_in = (sc[done] <= 0), (sc[done] <= issued[done])
    n = int(done.sum())
    return {"q": st["q"], "method": c["method"], "level": c["level"], "n": n,
            "model_held": float(model_in.mean()) if n else None, "adjusted_held": float(adj_in.mean()) if n else None,
            "model_ci": wilson(model_in.sum(), n), "adjusted_ci": wilson(adj_in.sum(), n), "issued": issued}


def from_log(key: str, log: Any, hours: float, now: float, band_pct: list[float]) -> tuple[list[float], dict[str, Any] | None]:
    """A crypto band in percent adjusted live. `log`: that band's logged rows (`as_of` in seconds; `lo`, `hi`, `y` as
    log moves; `y` empty until known), outcome known `hours` after `as_of`. Returns the band unchanged and None when
    the band has no stored choice. A replay gives the bands that were shown as long as config/brief_conformal.json is
    not rewritten."""
    log = log.sort_values("as_of")
    t = log["as_of"].to_numpy(float) / 3600
    known = np.where(log["y"].notna(), t + hours, np.inf)
    got = live(key, t, known, scores(log["lo"], log["hi"], log["y"]), now / 3600)
    if got is None:
        return band_pct, None
    got.pop("issued")
    lo, hi = adjust(*np.log1p(np.asarray(band_pct, float) / 100), got["q"])
    return [float(np.expm1(lo)) * 100, float(np.expm1(hi)) * 100], got
