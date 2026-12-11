"""Challenger models for the IHSG call, run in shadow beside the champion (round 12; rules:
scripts/research/brief_r12/PREREG.md part B). They never make the call unless brief/tournament.py promotes one on its
live record. Each mirrors the champion (`predict.columns`, `predict.walk_forward`: the same refits, ridge and rows) and
changes one thing:

    rupiah_ecb   USD/IDR from the ECB's reference rates instead of Yahoo's IDR=X in the two rupiah columns
    nickel_coal  plus nickel (NICK.L) and a coal proxy (ARLP): 5-day move, and the overnight move at 08:45
    bagged       a ridge-logistic ensemble: 25 fits on bootstrap rows and random 70% of the columns, averaged
    regime       plus every column times a high-volatility flag (20-session volatility above its 250-session median)
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief import predict

NAMES = ("rupiah_ecb", "nickel_coal", "bagged", "regime")
# Admitted on 2010-2019 (Brier not above the champion's; scripts/research/brief_r12/ihsg_design_out.txt). At 08:45 the
# other three scored worse and are not run.
ADMITTED = {"evening": NAMES, "morning": ("rupiah_ecb",)}
FAMILY = {"evening": "ihsg_1630", "morning": "ihsg_0845"}
BAGS, SHARE, SEED = 25, 0.7, 12


def regime_frame(f: pd.DataFrame, cols: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """`f` plus `x_<col>` = col x flag; the flag is known at 16:30 on the row's day (its volatility and the 250 before)."""
    vol = f["e_ihsg_vol20"]
    flag = (vol > vol.rolling(250, min_periods=120).median()).astype(float)
    extra = {f"x_{c}": f[c] * flag for c in cols}
    return f.assign(**extra), cols + list(extra)


def cols_for(f: pd.DataFrame, name: str, when: str, horizon: str = "next", opens: bool = True) -> list[str]:
    base = predict.columns(f, when, horizon, opens)
    if name == "rupiah_ecb":
        swap = {"e_usdidr_r5": "e_usdidr_ecb_r5", "m_usdidr": "m_usdidr_ecb"}
        return [swap.get(c, c) for c in base]
    if name == "nickel_coal":
        add = ["e_nickel_r5", "e_coal_r5"] + (["m_nickel", "m_coal"] if when == "morning" else [])
        if missing := [c for c in add if c not in f.columns]:  # never fall back to the champion's own columns
            raise KeyError(f"nickel_coal needs {missing}")
        return base + add
    return base


def _bagged_fit(x: np.ndarray, y: np.ndarray, ridge: float, rng: np.random.Generator) -> list[tuple[np.ndarray, np.ndarray]]:
    k = x.shape[1]
    out = []
    for _ in range(BAGS):
        rows = rng.integers(0, len(x), len(x))
        use = np.sort(rng.choice(k, max(1, round(SHARE * k)), replace=False))
        out.append((use, predict._fit(x[rows][:, use], y[rows], ridge)))
    return out


def _bagged_p(models: list[tuple[np.ndarray, np.ndarray]], z: np.ndarray) -> np.ndarray:
    return np.mean([1 / (1 + np.exp(-(np.c_[z[:, use], np.ones(len(z))] @ w))) for use, w in models], axis=0)


def walk_forward(f: pd.DataFrame, name: str, when: str, horizon: str = "next", opens: bool = True,
                 last_only: bool = False) -> pd.DataFrame:
    """As `predict.walk_forward` (same blocks, ridge, rows and calibration) for one challenger. `last_only`: for the
    ensemble, the newest block only (enough for today's reading)."""
    cols = cols_for(f, name, when, horizon, opens)
    if name == "regime":
        f, cols = regime_frame(f, cols)
    if name != "bagged":
        return predict.walk_forward(f, when, horizon, cols=cols)
    ridge, h = predict.RIDGE[when], predict.HORIZONS[horizon]
    x_all, y_all = f[cols].to_numpy(float), f[f"y_{horizon}"].to_numpy(float)
    p = np.full(len(f), np.nan)
    starts = list(range(predict.MIN_TRAIN, len(f), predict.REFIT))
    for start in starts[-1:] if last_only else starts:
        end = start - h
        tx, ty = x_all[:end], y_all[:end]
        mu, sd = np.nanmean(tx, axis=0), np.nanstd(tx, axis=0)
        sd[~(sd > 0)] = 1.0
        ok = np.isfinite(ty) & (ty != 0)
        block = slice(start, min(start + predict.REFIT, len(f)))
        models = _bagged_fit(predict._z(tx[ok], mu, sd), (ty[ok] > 0).astype(float), ridge, np.random.default_rng(SEED + start))
        p[block] = _bagged_p(models, predict._z(x_all[block], mu, sd))
    return pd.DataFrame({"p": p, "y": y_all}, index=f.index)


def today(f: pd.DataFrame, when: str, opens: bool = True) -> dict[str, float]:
    """The champion's and each challenger's chance of an up next session for the newest row of `f`."""
    out = {"champion": float(predict.walk_forward(f, when, "next", cols=predict.columns(f, when, "next", opens))["p"].iloc[-1])}
    for name in ADMITTED[when]:
        try:
            out[name] = float(walk_forward(f, name, when, "next", opens, last_only=True)["p"].iloc[-1])
        except Exception:  # noqa: BLE001, S112 - a challenger whose input did not download sits this one out
            continue
    return {k: v for k, v in out.items() if np.isfinite(v)}


def latest_state(px: pd.DataFrame | None = None, now: pd.Timestamp | None = None) -> dict[str, Any]:
    """Which IHSG calls may be logged now, and their keys: the 16:30 call for the newest session D until the next
    session opens (09:00 Jakarta), and the 08:45 call once the US night and the Asian opens are in, also before 09:00."""
    px = predict.download() if px is None else px
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    f = predict.features(px, predict.official_close())
    last = f.index[-1]
    opens_at = (last + pd.tseries.offsets.BDay(1) + pd.Timedelta("09:00:00")).tz_localize("Asia/Jakarta").tz_convert("UTC")
    night_in = bool(px["^GSPC"].dropna().index[-1] >= last)
    return {"f": f, "date": last, "before_open": bool(now < opens_at), "night_in": night_in,
            "asia_open_in": predict.asia_open_in(px, last)}


def epoch(d: Any) -> int:
    """The shadow log's key for an IDX session: its date at 00:00 UTC, in seconds."""
    return int(pd.Timestamp(d).tz_localize("UTC").timestamp())


def outcomes(f: pd.DataFrame) -> pd.Series:
    """The next session's move for every session, keyed as the shadow log (the champion's own outcome definition)."""
    y = f["y_next"].copy()
    y.index = [epoch(d) for d in f.index]
    return y


def log_ihsg(now: pd.Timestamp | None = None) -> list[str]:
    """Log the champion's and the admitted challengers' next-session chances for the newest session, once per decision
    and only before the next session opens: the 16:30 call any time until then, the 08:45 call once the US night and the
    Asian opens are in. Returns the families logged now (none: nothing due, or already logged)."""
    from edgewise.brief import tournament

    st = latest_state(now=now)
    key, done = epoch(st["date"]), []
    if not st["before_open"]:
        return done
    made = (pd.Timestamp.now(tz="UTC") if now is None else now).timestamp()
    for when in ("evening", "morning"):
        if when == "morning" and not (st["night_in"] and st["asia_open_in"]):
            continue
        if tournament.logged(FAMILY[when], "next", key):
            continue
        tournament.record(FAMILY[when], "next", key, today(st["f"], when), made)
        done.append(FAMILY[when])
    return done


# ── crypto: Deribit DVOL (Bitcoin's 30-day implied volatility), free, public, no key ──────────────────────────────────
DVOL_URL = "https://www.deribit.com/api/v2/public/get_volatility_index_data"


def dvol(start: pd.Timestamp, end: pd.Timestamp, resolution: str = "3600") -> pd.Series:
    """DVOL closes stamped with each candle's OPEN time, for candles that closed by `end`. Deribit sends the newest 1,000
    rows of a window and a `continuation` stamp for the rest, so pages walk backwards."""
    import json
    import urllib.parse
    import urllib.request

    step = pd.Timedelta(seconds=int(resolution)) if resolution.isdigit() else pd.Timedelta(days=1)
    rows: dict[int, float] = {}
    to = int(end.timestamp() * 1000)
    while True:
        q = urllib.parse.urlencode({"currency": "BTC", "start_timestamp": int(start.timestamp() * 1000), "end_timestamp": to,
                                    "resolution": resolution})
        with urllib.request.urlopen(urllib.request.Request(f"{DVOL_URL}?{q}", headers={"User-Agent": "edgewise"}), timeout=30) as r:
            got = json.loads(r.read())
        res = got.get("result") or {}
        if "error" in got or not isinstance(res.get("data"), list):  # a refusal can come back as HTTP 200
            raise RuntimeError(f"Deribit did not return DVOL ({got.get('error')})")
        rows |= {int(x[0]): float(x[4]) for x in res["data"]}
        nxt = res.get("continuation")
        if not nxt or nxt >= to or not res["data"]:
            break
        to = int(nxt)
    s = pd.Series(rows, dtype=float).sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True)
    return s[s.index + step <= end]


def dvol_hourly(dv: pd.Series, r: pd.Series) -> pd.DataFrame:
    """Rows labelled like Bitcoin's 1h rows (candle open time, known at its close). `r`: Bitcoin's hourly log returns."""
    lv = np.log(dv.reindex(r.index))
    rv = np.sqrt((r**2).rolling(24).mean() * 24 * 365)
    return pd.DataFrame({"dv_ch1": lv.diff(), "dv_ch24": lv.diff(24), "dv_vrp": np.exp(lv) / 100 - rv}, index=r.index)


def dvol_daily(dv: pd.Series, r: pd.Series) -> pd.DataFrame:
    """Rows labelled like the daily rows (candle open day, known at its close). `r`: Bitcoin's daily log returns."""
    lv = np.log(dv.reindex(r.index))
    rv = np.sqrt((r**2).rolling(30).mean() * 365)
    return pd.DataFrame({"dvd_lvl": lv, "dvd_ch1": lv.diff(), "dvd_ch7": lv.diff(7), "dvd_vrp": np.exp(lv) / 100 - rv}, index=r.index)


def chance(m: dict[str, Any], row: np.ndarray) -> float:
    """P(up) of a stored ridge-logistic challenger (crypto config) for one row, as it was fitted (`predict._z`)."""
    z = predict._z(np.asarray(row, float), np.array(m["mu"]), np.array(m["sd"]))
    return float(1 / (1 + np.exp(-(np.r_[z, 1.0] @ np.array(m["w"])))))
