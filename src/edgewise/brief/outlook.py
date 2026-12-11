"""The IHSG outlook for the next session, sharpened by measurement (vault: "2026-11-25 IDX Brief outlook study").

    frame(ctx)            one row per IDX session: what was known at 16:30 that day, what is known at 08:45 before the
                          next session (columns `m_*`), and the next session's outcome (columns `y_*`)
    outlook_view(ctx, i)  the brief's daily view for session i, from sessions before i and data final at 16:30 on i

Every figure in the view is read from sessions before `i` (their outcomes are final by i's close), so a view for a day
is the same whether or not later data exists (tests/test_brief_outlook.py). Rules were chosen on 2022-06..2025-05
(in-sample); the out-of-sample period (2025-06 on) had already been looked at once by D-038, so this study is a second
look at it, and only a forward test is proof.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief import data
from edgewise.ta import volatility as vol

# The exchange ran the pre-opening auction for about 6% of stocks until 2024-Q3 and for most stocks from 2025 (measured
# from its own summaries), and Yahoo's composite open equals the prior close on 199 sessions of 2022-23. The composite's
# open, gap and open-to-close are only read from this date on.
OPEN_FROM = pd.Timestamp("2025-01-01")
LOOKBACK = 250  # sessions of history the range bands are read from (as config/brief.yaml → index_range)
MIN_BUCKET = 60  # fewer sessions than this in a condition: no odds are shown
THIN = 100  # under this many sessions a figure is flagged thin

US = {"^GSPC": "spx", "^IXIC": "ndx", "^DJI": "dji", "EIDO": "eido", "^VIX": "vix", "^TNX": "tnx", "DX-Y.NYB": "dxy",
      "GC=F": "gold", "CL=F": "wti", "HG=F": "copper", "USDIDR=X": "usdidr", "BTC-USD": "btc"}
ASIA = {"^N225": "nikkei", "^HSI": "hsi", "000001.SS": "shanghai"}  # final before 16:30 Jakarta on the same day


def _ret(k: pd.DataFrame) -> pd.Series:
    return k["close"] / k["prev"] - 1


def frame(ctx: Any) -> pd.DataFrame:
    """Features and outcomes per session, cached on the context. Row i: plain columns are known at 16:30 on i, `m_*`
    at 08:45 on the next session's day, `y_*` once the next session closes."""
    got = ctx.__dict__.get("_outlook_frame")
    if got is not None:
        return got
    ix, d = ctx.index, ctx.dates
    c, h, lo = ix["close"], ix["high"], ix["low"]
    prev = c.shift(1)
    o = ix["open"].where((ix["open"] >= lo) & (ix["open"] <= h) & (d >= OPEN_FROM))
    f = pd.DataFrame(index=d)
    f["close"] = c
    f["ret1"], f["ret5"] = c / prev - 1, c / c.shift(5) - 1
    f["d20"], f["d50"] = c / c.rolling(20).mean() - 1, c / c.rolling(50).mean() - 1
    bars = pd.DataFrame({"open": o, "high": h, "low": lo, "close": c})
    for name, fn in (("parkinson", vol.parkinson), ("garman_klass", vol.garman_klass), ("yang_zhang", vol.yang_zhang),
                     ("close_to_close", vol.close_to_close)):
        f[f"sig_{name}"] = fn(bars, 20, 1) / 100  # daily sigma (periods_per_year=1)
    lr = np.log(c / prev)
    f["sig_ewma"] = np.sqrt((lr**2).ewm(alpha=0.06, adjust=False, min_periods=20).mean())  # RiskMetrics, lambda 0.94
    tr = pd.concat([h - lo, (h - prev).abs(), (lo - prev).abs()], axis=1).max(axis=1)
    f["sig_atr"] = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / c  # the brief's ATR % (build._atr_pct)
    f["vol_rank"] = f["sig_parkinson"].rolling(LOOKBACK, min_periods=120).rank(pct=True)
    liq = ctx.f["liquid"].fillna(False).astype(bool)
    r1, d20 = ctx.f["ret1"].where(liq), ctx.f["d20"].where(liq)
    f["adv_share"] = (r1 > 0).sum(axis=1) / r1.notna().sum(axis=1).replace(0, np.nan)
    f["above20_share"] = (d20 > 0).sum(axis=1) / d20.notna().sum(axis=1).replace(0, np.nan)
    if "fnet" in ctx.f:  # foreign net buying as a share of value traded (exchange summaries only)
        fn_, val = ctx.f["fnet"].sum(axis=1, min_count=1), ctx.p["value"].sum(axis=1, min_count=1)
        f["foreign"] = fn_ / val
        f["foreign5"] = fn_.rolling(5).sum() / val.rolling(5).sum()
        f["foreign20"] = fn_.rolling(20).sum() / val.rolling(20).sum()
        past = f["foreign"].shift(1).rolling(LOOKBACK, min_periods=120)
        f["foreign_z"] = (f["foreign"] - past.mean()) / past.std()
    for s, name in (US | ASIA).items():
        k = ctx.outside.get(s)
        if k is None:
            continue
        if s in ASIA:  # same-day close only; a holiday there leaves yesterday's move, which IHSG already traded on
            f[name] = _ret(k).where(pd.DatetimeIndex(k["date"]) == d)
        else:
            f[name] = _ret(k)
    if "vix" in f:
        f["vix_level"] = ctx.outside["^VIX"]["close"]

    # 08:45 Jakarta on the next session's day: the US session after the IHSG close is final, the open is not.
    t1 = data.decision_time(d[1:], ctx.cfg.get("morning_time", "08:45"))
    raw = data.outside()
    for s, name in US.items():
        if s not in ctx.outside or not (raw["symbol"] == s).any():
            continue
        k1 = data.known_at(raw, s, t1)
        c1 = pd.Series(np.r_[k1["close"].to_numpy(dtype=float), np.nan], index=d)
        c0 = ctx.outside[s]["close"]
        f[f"m_{name}"] = c1 / c0 - 1  # 0 when no new bar came in overnight (a US holiday)
        if name == "vix":
            f["m_vix_level"] = c1
    if "m_eido" in f and "m_usdidr" in f:  # EIDO's night beyond what IHSG already did on the day, in dollars
        f["m_eido_resid"] = (f["m_eido"] - (f["ret1"] - f["m_usdidr"])).where(f["m_eido"] != 0)

    nc, nh, nl, no = c.shift(-1), h.shift(-1), lo.shift(-1), o.shift(-1)
    f["y_cc"], f["y_lo"], f["y_hi"] = nc / c - 1, nl / c - 1, nh / c - 1
    f["y_gap"], f["y_oc"] = no / c - 1, nc / no - 1
    ctx.__dict__["_outlook_frame"] = f
    return f


# ── the range bands ─────────────────────────────────────────────────────────────────────────────────
def bands(f: pd.DataFrame, i: int, sig: str = "sig_atr", levels: tuple[float, ...] = (0.5, 0.8),
          mask: pd.Series | None = None) -> dict[str, float] | None:
    """Next-session low/high bounds for session i: quantiles of past (low, high vs close) / sigma over the last
    LOOKBACK sessions whose outcome is final by i, scaled by today's sigma. `mask` keeps only matching past sessions."""
    s = float(f[sig].iat[i])
    if not np.isfinite(s) or s <= 0:
        return None
    past = f.iloc[:i]
    ok = past["y_lo"].notna() & past["y_hi"].notna() & past[sig].gt(0)
    if mask is not None:
        ok &= mask.iloc[:i].fillna(False).astype(bool)
    past = past[ok].iloc[-LOOKBACK:]
    if len(past) < LOOKBACK // 2:
        return None
    zl, zh = past["y_lo"] / past[sig], past["y_hi"] / past[sig]
    cl = float(f["close"].iat[i])
    out: dict[str, float] = {"sessions": len(past)}
    for b in levels:
        q = (1 - b) / 2
        out[f"low{int(b * 100)}"] = cl * (1 + float(zl.quantile(q)) * s)
        out[f"high{int(b * 100)}"] = cl * (1 + float(zh.quantile(1 - q)) * s)
    return out


# ── the daily view ──────────────────────────────────────────────────────────────────────────────────
def _col(f: pd.DataFrame, name: str) -> pd.Series:
    return f[name] if name in f else pd.Series(np.nan, index=f.index)


# Regimes known at 16:30. Each one made the next session's move larger (or smaller) than usual in both in-sample halves
# and out of sample; none moved the direction the same way in all three, so the view reads only size from them.
# The list was settled with the out-of-sample period visible (see the study note).
CONDITIONS: list[tuple[str, str, Any]] = [
    ("vol_high", "the IHSG's volatility (Parkinson, 20 sessions) is in the top fifth of its past 250 sessions",
     lambda f: _col(f, "vol_rank") >= 0.8),
    ("vol_low", "the IHSG's volatility is in the bottom fifth of its past 250 sessions", lambda f: _col(f, "vol_rank") <= 0.2),
    ("below_mas", "the IHSG is below both MA20 and MA50", lambda f: (_col(f, "d20") < 0) & (_col(f, "d50") < 0)),
    ("above_mas", "the IHSG is above both MA20 and MA50", lambda f: (_col(f, "d20") > 0) & (_col(f, "d50") > 0)),
    ("foreign_selling", "foreigners were net sellers over the last 20 sessions", lambda f: _col(f, "foreign20") < 0),
    ("foreign_buying", "foreigners were net buyers over the last 20 sessions", lambda f: _col(f, "foreign20") > 0),
    ("breadth_weak", "under 30% of liquid stocks are above their MA20", lambda f: _col(f, "above20_share") < 0.3),
    ("breadth_strong", "over 70% of liquid stocks are above their MA20", lambda f: _col(f, "above20_share") > 0.7),
]
NOT_TESTED = [
    "Dealer gamma (GEX): historical open interest is paid data, so it cannot be backtested (D-057). Live snapshot only.",
    "Liquidation map: crypto only, and liquidation history is paid (D-060). Not an IHSG input.",
    "VIX decomposition: needs daily S&P 500 option smiles (D-057).",
    "Coal, palm oil and nickel: no clean free daily series on Yahoo (coal MTF=F: 1,004 of 1,026 bars flat, ends 2025-12).",
    "Broker summary and intraday order flow: paid data.",
]
SOURCE = "vault/40-Backtests/2026-11-25 IDX Brief outlook study.md"
RANGE_BY_NIGHT = ("About as good as the evening band, not better. Pinball loss against it: -1.5% (50% band) and -0.9% "
                  "(80%) on 2023-12..2025-05, -3.7% and 0% out of sample; the 80% band held 74.6% and 79.9% (evening "
                  "band 77.5% and 82.5%). Use it to see where the band shifts after a big US night.")


def _num(x: Any, nd: int = 4) -> float | None:
    return None if x is None or not np.isfinite(x) else round(float(x), nd)


def _stats(y: pd.Series) -> dict[str, Any]:
    n = len(y)
    if n < MIN_BUCKET:
        return {"sessions": n, "up_rate": None, "avg_move_pct": None, "avg_abs_pct": None}
    return {"sessions": n, "up_rate": _num((y > 0).mean()), "avg_move_pct": _num(100 * y.mean(), 3),
            "avg_abs_pct": _num(100 * y.abs().mean(), 3)}


def _range(ctx: Any, f: pd.DataFrame, i: int) -> dict[str, Any]:
    cols = [k for k in ctx.bands.columns if k != "atr_pct"]
    bd, past, close = ctx.bands.iloc[i], f.iloc[:i], float(f["close"].iat[i])
    hist = ctx.bands.iloc[:i]
    lo, hi = past["close"] * (1 + past["y_lo"]), past["close"] * (1 + past["y_hi"])
    out: dict[str, Any] = {"method": ("ATR-scaled empirical quantiles, then an online conformal correction that keeps "
                                      "the stated share (round 12); the model's own band is `*_model`"),
                           **{k: _num(bd[k], 2) for k in cols}}
    for b in sorted({k[3:] for k in cols if k.startswith("low")}):
        lk, hk = f"low{b}", f"high{b}"
        out[f"width{b}_pct"] = _num(100 * (bd[hk] - bd[lk]) / close, 2)
        done = past["y_lo"].notna() & hist[lk].notna()
        last = done[done].index[-LOOKBACK:]
        held = ((lo >= hist[lk]) & (hi <= hist[hk]))[last]
        out[f"held{b}"] = {"rate": _num(held.mean()) if len(held) else None, "sessions": len(held)}
    out["finding"] = ("Kept: 11 alternatives (close-to-close, EWMA, Parkinson, Garman-Klass and Yang-Zhang sigma; "
                      "lognormal bands; VIX- and US-night-conditioned bands) were no sharper at the same coverage.")
    return out


def _regime(f: pd.DataFrame, i: int, ok: pd.Series, base: dict[str, Any]) -> dict[str, Any]:
    y, rows = f["y_cc"].iloc[:i], []
    for key, words, fn in CONDITIONS:
        m = fn(f).fillna(False).astype(bool)
        if not m.iat[i]:
            continue
        s = _stats(y[ok & m.iloc[:i]])
        rows.append({"key": key, "if": words, **s, "thin": s["sessions"] < THIN})
    sized = [r for r in rows if r["avg_abs_pct"] is not None and base["avg_abs_pct"]]
    if sized:
        top = max(sized, key=lambda r: abs(np.log(r["avg_abs_pct"] / base["avg_abs_pct"])))
        ratio = top["avg_abs_pct"] / base["avg_abs_pct"]
        size = "larger than usual" if ratio >= 1.2 else "smaller than usual" if ratio <= 0.85 else "about usual"
        line = (f"Next-session moves are likely {size}: after sessions where {top['if']}, "
                f"the IHSG moved {top['avg_abs_pct']:.2f}% on average ({top['sessions']} sessions) against "
                f"{base['avg_abs_pct']:.2f}% for all {base['sessions']}. No tested condition shifts the direction.")
    else:
        line = "No tested regime is active today with enough history; read the range band alone."
    return {"line": line, "conditions": rows, "checked": len(CONDITIONS)}


def _morning(f: pd.DataFrame, i: int, ok: pd.Series) -> dict[str, Any]:
    # imported here, not at the top: build will import this module
    from edgewise.brief.build import NIGHT_BUCKETS

    past, spx_all = f.iloc[:i], _col(f, "m_spx")
    y, spx = past["y_cc"], spx_all.iloc[:i]
    night = ok & spx.notna() & spx.ne(0)  # 0: no US session that night
    opened = past["y_oc"].notna()
    rows = []
    for lo, hi, words in NIGHT_BUCKETS:
        m = night & spx.gt(lo) & spx.le(hi)
        mo = m & opened
        rows.append({"if": f"S&P 500 {words}", **_stats(y[m]), "open_sessions": int(mo.sum()),
                     "open_thin": int(mo.sum()) < THIN,
                     "avg_gap_pct": _num(100 * past["y_gap"][mo].mean(), 3) if mo.sum() >= MIN_BUCKET // 2 else None,
                     "open_to_close_up_rate": _num((past["y_oc"][mo] > 0).mean()) if mo.sum() >= MIN_BUCKET // 2 else None})
    by_band = []
    for lo, hi, words in NIGHT_BUCKETS:  # the band read from past sessions after the same kind of night
        bd = bands(f, i, "sig_atr", mask=spx_all.between(lo, hi, inclusive="right") & spx_all.ne(0))
        by_band.append({"if": f"S&P 500 {words}", **({k: _num(v, 2) if k != "sessions" else int(v)
                                                      for k, v in bd.items()} if bd else {"sessions": 0})})
    hit = (np.sign(spx[night]) == np.sign(y[night]))
    on = night & opened
    hit_oc = (np.sign(spx[on]) == np.sign(past["y_oc"][on]))
    return {"at": "08:45 Jakarta, after the US close", "by_night": rows,
            "follow_night_close": {"hit_rate": _num(hit.mean()) if len(hit) else None, "sessions": len(hit)},
            "follow_night_open_to_close": {"hit_rate": _num(hit_oc.mean()) if len(hit_oc) else None,
                                           "sessions": len(hit_oc)},
            "range_by_night": by_band, "range_by_night_finding": RANGE_BY_NIGHT,
            "reading": ("The S&P 500's night calls the IHSG's close, but through the opening gap: from the open the "
                        "same rule is near a coin flip. A predictable gap is not a trade at the open.")}


def outlook_view(ctx: Any, i: int) -> dict[str, Any] | None:
    """The sharpened daily view for session i (see the module docstring). None when history is too short."""
    f = frame(ctx)
    if i < 1 or i >= len(f) or not np.isfinite(f["close"].iat[i]):
        return None
    ok = f["y_cc"].iloc[:i].notna()
    if ok.sum() < 2 * MIN_BUCKET:
        return None
    y = f["y_cc"].iloc[:i]
    base = _stats(y[ok])
    past = f.iloc[:i]
    opened = past["y_oc"].notna()
    habit = {"since": OPEN_FROM.date().isoformat(), "sessions": int(opened.sum()),
             "gap_up_rate": _num((past["y_gap"][opened] > 0).mean()) if opened.any() else None,
             "avg_gap_pct": _num(100 * past["y_gap"][opened].mean(), 3) if opened.any() else None,
             "open_to_close_up_rate": _num((past["y_oc"][opened] > 0).mean()) if opened.any() else None,
             "avg_open_to_close_pct": _num(100 * past["y_oc"][opened].mean(), 3) if opened.any() else None}
    rng, morning = _range(ctx, f, i), _morning(f, i, ok)
    h80, fn_ = rng.get("held80", {}), morning["follow_night_close"]
    parts = []
    if h80.get("rate") is not None:
        parts.append(f"Range: the brief's 80% band held {h80['rate']:.0%} of the last {h80['sessions']} sessions.")
    parts.append(f"At 16:30 there is no measured direction edge: the IHSG closed up {base['up_rate']:.0%} of "
                 f"{base['sessions']} sessions.")
    if fn_["hit_rate"] is not None:
        parts.append(f"At 08:45 the S&P 500 night's sign called the close {fn_['hit_rate']:.0%} of {fn_['sessions']} "
                     "sessions, through the gap.")
    oc = habit["open_to_close_up_rate"]
    if oc is not None and habit["sessions"] >= MIN_BUCKET:
        parts.append(f"Since {habit['since']} the composite closed above its open {oc:.0%} of {habit['sessions']} "
                     "sessions" + (": do not chase the open." if oc < 0.5 else "."))
    return {"date": f.index[i].date().isoformat(), "decision_time": "16:30 Jakarta", "verdict": " ".join(parts),
            "base": base, "range": rng, "regime": _regime(f, i, ok, base),
            "direction_at_close": {"edge": False, "up_rate": base["up_rate"], "sessions": base["sessions"],
                                   "finding": ("28 features known at 16:30 (US, Asia, commodities, dollar, rates, VIX, "
                                               "Bitcoin, IHSG trend and volatility, breadth, foreign flow) were tested; "
                                               "none called the next close in both in-sample halves and out of sample, "
                                               "and a walk-forward model scored below always saying up.")},
            "morning": morning, "open_habit": habit, "not_tested": NOT_TESTED, "source": SOURCE}
