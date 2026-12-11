"""IHSG direction model: bullish or bearish for the next session, the session after and the next five sessions.

What it is: a regularised logistic regression per horizon, refitted once a year on everything before that year
(walk-forward), on the IHSG's own state, same-day Asian closes, and the last US session, dollar, rupiah, rates, credit
and commodities that were public at the decision time. Two decision times:
  evening  16:30 Jakarta on session D: US bars dated before D, Asian bars dated D, currency bars dated before D
  morning  08:45 Jakarta before session T (the one after D): the same plus everything dated before T, i.e. the US night,
           and for the next-session call the opening prints of Tokyo, Seoul and Taipei on T (public by 08:20 Jakarta)
Yahoo's daily bars carry no clock time, so the rule is by date and errs on the late side (a bar dated D is never used
on the evening of D unless its market closes before 16:30 Jakarta).

What it is not: certain. A fitted probability near 50% is a coin flip and is shown as one. `evaluate` reports the
out-of-sample hit rate against "always up" and against "tomorrow repeats today"; `monte_carlo` says how far luck alone
moves a hit rate of that length. Measured results: vault/40-Backtests/2026-11-26 IHSG direction model.md; the Asian
opening gap was added after one pre-registered test (vault/40-Backtests/2026-12-09 IDX brief backtest.md).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from edgewise.brief import data
from edgewise.data.market import DataError

PRICES = data.CACHE / "predict_daily.parquet"
INDEX = "^JKSE"
# Yahoo symbol -> (short name, kind). kind sets when a bar dated D is usable (see the module docstring).
US_RET = {"^GSPC": "spx", "^IXIC": "ndx", "EEM": "eem", "EIDO": "eido", "HYG": "hyg", "CL=F": "wti", "GC=F": "gold",
          "HG=F": "copper", "DX-Y.NYB": "dxy"}
US_LEVEL = {"^VIX": "vix", "^TNX": "us10y", "^MOVE": "move"}
FX = {"IDR=X": "usdidr"}
ASIA = {"^N225": "nikkei", "^HSI": "hsi", "000001.SS": "shanghai", "^KS11": "kospi", "^TWII": "taiex", "^AXJO": "asx"}
CRYPTO = {"BTC-USD": "btc"}
# Round 12 challenger inputs only (brief/challengers.py); the champion never reads them. Nickel: WisdomTree Nickel ETC in
# London (from 2008). Coal: Alliance Resource Partners, a US coal producer, as a proxy: no free coal price runs past
# 2025-12-26 (Yahoo MTF=F). ECB:USDIDR is the ECB's reference rate crossed through the euro (brief/week._ecb).
EXTRA = {"NICK.L": "nickel", "ARLP": "coal", "ECB:USDIDR": "usdidr_ecb"}
SYMBOLS = [INDEX, *US_RET, *US_LEVEL, *FX, *ASIA, *CRYPTO, "NICK.L", "ARLP"]
# When a daily bar is final, local time. Yahoo serves today's unfinished bar under today's date; `finished` drops it,
# so a half-traded US session is never read as that day's close.
FINAL = {INDEX: ("Asia/Jakarta", "16:15"), "^N225": ("Asia/Tokyo", "15:30"), "^HSI": ("Asia/Hong_Kong", "16:10"),
         "000001.SS": ("Asia/Shanghai", "15:00"), "^KS11": ("Asia/Seoul", "15:30"), "^TWII": ("Asia/Taipei", "13:30"),
         "^AXJO": ("Australia/Sydney", "16:10"), "IDR=X": ("Europe/London", "23:59"), "BTC-USD": ("UTC", "23:59"),
         "NICK.L": ("Europe/London", "16:35"), "ECB": ("Europe/Berlin", "16:00")}
US_FINAL = ("America/New_York", "17:00")  # futures settle at 17:00; indexes and ETFs are final earlier
# Markets whose opening print on the morning of T feeds the 08:45 call. Tokyo and Seoul open 07:00 Jakarta (Seoul 08:00
# on its two late-open days a year), Taipei 08:00; Yahoo shows them about 20 minutes late, so all are public by 08:20.
ASIA_OPEN = ("^N225", "^KS11", "^TWII")
OPEN_SEEN = ("Asia/Jakarta", "08:20")
LABEL = {"spx": "S&P 500", "ndx": "Nasdaq", "eem": "Emerging-market stocks (EEM)", "eido": "Indonesia ETF in New York (EIDO)",
         "hyg": "US high-yield bonds (HYG)", "wti": "Oil (WTI)", "gold": "Gold", "copper": "Copper", "dxy": "Dollar index",
         "vix": "VIX", "us10y": "US 10-year yield", "move": "Bond volatility (MOVE)", "usdidr": "USD/IDR (rupiah weaker when up)",
         "nikkei": "Nikkei", "hsi": "Hang Seng", "shanghai": "Shanghai", "kospi": "KOSPI", "taiex": "TAIEX", "asx": "ASX 200",
         "btc": "Bitcoin", "ihsg": "IHSG"}
START = "2004-01-01"   # EEM and the Asian currencies begin 2003; rows before this are not used
MIN_TRAIN = 1500       # sessions of history before the first forecast
REFIT = 250            # sessions between refits (about a year)
# Chosen on forecasts made before TEST_FROM only (the design period, 2010 to 2019): a short feature list scored the
# same or better than all 64 columns, and these penalties gave the lowest Brier score there.
COMPACT = ["e_ihsg_r1", "e_ihsg_r5", "e_ihsg_d20", "e_ihsg_d200", "e_ihsg_vol20", "e_asia_r1", "e_ihsg_vs_asia", "e_spx_r1",
           "e_spx_r5", "e_vix_lvl", "e_vix_r5", "e_usdidr_r5", "e_dxy_r5", "e_us10y_r5", "e_eem_r5", "e_wti_r5"]
NIGHT = ["m_spx", "m_ndx", "m_eem", "m_eido", "m_vix", "m_usdidr", "m_dxy", "m_wti", "m_us10y"]
# Added to the 08:45 next-session model only, the one model it was tested in: it passed the design rule on 2010-2019
# and one read of 2020 to Dec 2026 (61.3% against 59.1% without it, same 1,671 days, McNemar p = 0.016).
OPEN = ["m_asia_open"]
RIDGE = {"evening": 0.1, "morning": 0.02}  # L2 penalty on standardised weights
TIERS = (0.05, 0.10, 0.15, 0.20)  # distance of the probability from 50% that earns a call its label
HORIZONS = {"next": 1, "after": 2, "week": 5}
TEST_FROM = "2020-01-01"  # forecasts before this were used to choose features and the penalty; after it, read once
# Round 12 calibration (scripts/research/brief_r12/ihsg_calib_out.txt): on 2010-2019 the 08:45 next-session model with the
# Asian opens was under-confident (expected calibration error 4.7 points, one bin 8.4 points off), so its chance is
# sharpened as sigmoid(a x logit p), fitted there. Symmetric: no call changes side; only how sure it reads.
TEMPERATURE = {("morning", "next"): 1.195}


# ── data ─────────────────────────────────────────────────────
def download(refresh: bool = False, ttl_hours: float = 3) -> pd.DataFrame:
    """Daily closes of the IHSG and every driver, full history, cached on disk. Columns: Yahoo symbols, plus
    `^JKSE:high`, `^JKSE:low` and `<symbol>:open` for the ASIA_OPEN markets. A stale cache is used when Yahoo fails."""
    if PRICES.exists() and not refresh and _fresh(ttl_hours):
        return pd.read_parquet(PRICES)
    try:
        import yfinance as yf

        raw = yf.download(SYMBOLS, period="max", interval="1d", auto_adjust=False, group_by="ticker", threads=True,
                          progress=False)
        px = pd.DataFrame({s: raw[s]["Close"] for s in SYMBOLS if s in raw.columns.get_level_values(0)})
        px[f"{INDEX}:high"], px[f"{INDEX}:low"] = raw[INDEX]["High"], raw[INDEX]["Low"]
        for s in ASIA_OPEN:
            if s in px:
                px[f"{s}:open"] = raw[s]["Open"]
        px.index = pd.DatetimeIndex(px.index).tz_localize(None).normalize()
        old = pd.read_parquet(PRICES) if PRICES.exists() else None
        for sym in SYMBOLS:  # Yahoo drops a symbol from a batch now and then: ask again alone, then keep the saved history
            if sym in px and px[sym].notna().sum() > 250:
                continue
            one = yf.Ticker(sym).history(period="max", auto_adjust=False)["Close"].dropna()
            one.index = pd.DatetimeIndex(one.index).tz_localize(None).normalize()
            if len(one) <= 250 and old is not None and sym in old:
                one = old[sym].dropna()
            px = px.reindex(px.index.union(one.index))
            px[sym] = one[~one.index.duplicated(keep="last")]
        px = px[~px.index.duplicated(keep="last")].sort_index()
        try:  # a challenger input only: when the ECB is down, the saved history stays
            from edgewise.brief import week

            ecb = week._ecb()["USDIDR"].dropna()
            px = px.reindex(px.index.union(ecb.index))
            px["ECB:USDIDR"] = ecb
        except Exception:  # noqa: BLE001
            if old is not None and "ECB:USDIDR" in old:
                px["ECB:USDIDR"] = old["ECB:USDIDR"]
        if old is not None:
            # Yahoo serves yesterday's Asian bars with no close from their local midnight until some time the next day
            # (seen 2026-12-09 06:02 and 06:54 Jakarta, all six indexes): keep the finished values saved the evening before
            new = px.index[-7:]
            px.loc[new] = px.loc[new].combine_first(old.reindex(index=new, columns=px.columns))
        px = finished(px)
        if px[INDEX].notna().sum() < MIN_TRAIN:
            raise DataError("Yahoo returned too little IHSG history.")
        PRICES.parent.mkdir(parents=True, exist_ok=True)
        px.to_parquet(PRICES)
        return px
    except Exception as e:
        if PRICES.exists():
            return pd.read_parquet(PRICES)
        raise DataError(f"The driver history did not download ({type(e).__name__}).") from e


def _fresh(ttl_hours: float) -> bool:
    """The cache is young enough, and was not written before today's Asian opens became public."""
    made, now = pd.Timestamp(PRICES.stat().st_mtime, unit="s", tz="UTC"), pd.Timestamp.now(tz="UTC")
    seen = (now.tz_convert(OPEN_SEEN[0]).normalize() + pd.Timedelta(f"{OPEN_SEEN[1]}:00")).tz_convert("UTC")
    return bool(now - made < pd.Timedelta(hours=ttl_hours) and not made < seen <= now)


def finished(px: pd.DataFrame, now: pd.Timestamp | None = None) -> pd.DataFrame:
    """The same frame with each symbol's newest bar blanked while its market has not closed that day (an opening
    print: while it is not public yet)."""
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    px = px.copy()
    for col in px.columns:
        s = px[col].dropna()
        if s.empty:
            continue
        tz, hhmm = OPEN_SEEN if col.endswith(":open") else FINAL.get(col.split(":")[0], US_FINAL)
        done = (s.index[-1] + pd.Timedelta(f"{hhmm}:00")).tz_localize(tz).tz_convert("UTC")
        if now < done:
            px.loc[s.index[-1], col] = np.nan
    return px


def _asof(s: pd.Series, dates: pd.DatetimeIndex, strict: bool) -> tuple[np.ndarray, np.ndarray]:
    """For each date: (value, bar date) of the last bar dated before it (`strict`) or on or before it."""
    s = s.dropna()
    if s.empty:
        return np.full(len(dates), np.nan), np.full(len(dates), np.datetime64("NaT"))
    pos = np.searchsorted(s.index.values, dates.values, side="left" if strict else "right") - 1
    ok = pos >= 0
    val = np.where(ok, s.to_numpy(float)[np.clip(pos, 0, None)], np.nan)
    when = np.where(ok, s.index.values[np.clip(pos, 0, None)], np.datetime64("NaT"))
    return val, when


def _rsi(c: pd.Series, n: int = 14) -> pd.Series:
    d = c.diff()
    up, dn = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def features(px: pd.DataFrame, close: pd.Series | None = None) -> pd.DataFrame:
    """One row per IDX session D. `e_*`: known at 16:30 on D. `m_*`: added by 08:45 before the next session.
    `y_next`, `y_after`, `y_week`: the outcomes (NaN until they exist). `close` overrides Yahoo's IHSG closes where
    given (the exchange's own figures, which Yahoo trails by a session)."""
    c = px[INDEX].dropna()
    if close is not None:
        c = close.dropna().combine_first(c)
    c = c[c.index >= pd.Timestamp(START) - pd.Timedelta(days=400)]
    d = pd.DatetimeIndex(c.index)
    nxt = pd.DatetimeIndex(np.r_[d[1:].values, (d[-1] + pd.tseries.offsets.BDay(1)).to_datetime64()])  # the session after D
    f = pd.DataFrame(index=d)
    r = c.pct_change()
    f["e_ihsg_r1"], f["e_ihsg_r1_prev"], f["e_ihsg_r5"], f["e_ihsg_r20"] = r, r.shift(1), c.pct_change(5), c.pct_change(20)
    for n in (20, 50, 200):
        f[f"e_ihsg_d{n}"] = c / c.rolling(n).mean() - 1
    f["e_ihsg_rsi"] = _rsi(c) / 100 - 0.5
    v20, v60 = r.rolling(20).std(), r.rolling(60).std()
    f["e_ihsg_vol20"], f["e_ihsg_volratio"] = v20, v20 / v60 - 1
    f["e_ihsg_dd60"] = c / c.rolling(60).max() - 1
    sign = np.sign(r.fillna(0))
    f["e_ihsg_streak"] = sign.groupby((sign != sign.shift()).cumsum()).cumcount().add(1) * sign
    f["e_mon"], f["e_fri"] = (d.dayofweek == 0).astype(float), (d.dayofweek == 4).astype(float)

    asia_today = []
    for sym, name in ASIA.items():
        if sym not in px:
            continue
        s = px[sym].dropna()
        v, when = _asof(s.pct_change(), d, strict=False)
        same = when == d.values  # only a bar from the same day is news; a holiday there means no news
        f[f"e_{name}_r1"] = np.where(same, v, 0.0)
        asia_today.append(np.where(same, v, np.nan))
    if asia_today:
        with np.errstate(all="ignore"):
            f["e_asia_r1"] = np.nan_to_num(np.nanmean(np.array(asia_today), axis=0))
        f["e_ihsg_vs_asia"] = f["e_ihsg_r1"] - f["e_asia_r1"]
    if all(f"{s}:open" in px for s in ASIA_OPEN):  # the opening print on the morning of T against that market's last close
        gaps = []
        for sym in ASIA_OPEN:
            o = px[f"{sym}:open"].dropna()
            o = o[o > 0]
            gaps.append((o / _asof(px[sym], pd.DatetimeIndex(o.index), strict=True)[0] - 1).reindex(nxt).to_numpy())
        with np.errstate(all="ignore"):
            f["m_asia_open"] = np.nan_to_num(np.nanmean(np.array(gaps), axis=0))  # a market shut on T is left out; none open: 0

    def late(sym: str, name: str, level: bool) -> None:
        if sym not in px:
            return
        s = px[sym].dropna()
        one = s.diff() if level else s.pct_change()
        five = s.diff(5) if level else s.pct_change(5)
        f[f"e_{name}_r1"] = _asof(one, d, strict=True)[0]
        f[f"e_{name}_r5"] = _asof(five, d, strict=True)[0]
        if level:
            f[f"e_{name}_lvl"] = _asof(np.log(s) if name == "vix" else s, d, strict=True)[0]
        else:
            f[f"e_{name}_r20"] = _asof(s.pct_change(20), d, strict=True)[0]
        a, b = _asof(s, d, strict=True)[0], _asof(s, nxt, strict=True)[0]  # the last bar on the evening, and by the morning
        f[f"m_{name}"] = (b - a) if level else (b / a - 1)                  # 0 when nothing new came in overnight

    for sym, name in US_RET.items():
        late(sym, name, False)
    for sym, name in US_LEVEL.items():
        late(sym, name, True)
    for sym, name in (FX | CRYPTO | EXTRA).items():
        late(sym, name, False)

    for key, h in HORIZONS.items():
        f[f"y_{key}"] = c.shift(-h) / c.shift(-(h - 1) if key == "after" else 0) - 1
    f["close"] = c
    return f[f.index >= START]


# ── the model ────────────────────────────────────────────────
def _fit(x: np.ndarray, y: np.ndarray, ridge: float) -> np.ndarray:
    """Logistic regression weights (bias last) minimising mean log loss + ridge / 2 x |w|^2 (bias not penalised)."""
    xb = np.c_[x, np.ones(len(x))]

    def loss(w: np.ndarray) -> tuple[float, np.ndarray]:
        z = xb @ w
        p = 1 / (1 + np.exp(-z))
        g = xb.T @ (p - y) / len(y)
        g[:-1] += ridge * w[:-1]
        return float(np.mean(np.logaddexp(0, z) - y * z) + ridge / 2 * w[:-1] @ w[:-1]), g

    return minimize(loss, np.zeros(xb.shape[1]), jac=True, method="L-BFGS-B").x


def _z(a: np.ndarray, mu: np.ndarray, sd: np.ndarray) -> np.ndarray:
    """Standardised and clipped; a driver with no value yet (not listed, or a holiday) counts as average."""
    return np.clip(np.nan_to_num((a - mu) / sd), -5, 5)


def columns(f: pd.DataFrame, when: str, horizon: str = "next", opens: bool = True) -> list[str]:
    """The model's columns. The Asian opening gap is in the 08:45 next-session model only; `opens` False gives that
    model without it, for the hours before the opens are in."""
    extra = NIGHT + (OPEN if horizon == "next" and opens else []) if when == "morning" else []
    return [k for k in COMPACT + extra if k in f.columns]


def asia_open_in(px: pd.DataFrame, last: pd.Timestamp) -> bool:
    """True when the opening gap for the session after `last` can be trusted: at least one ASIA_OPEN market has printed
    its open for that date, and each that has also has its close of the weekday before (a gap measured from an older
    close, after a holiday there or a hole in Yahoo's bars, is left to the model without the opens)."""
    day = last + pd.tseries.offsets.BDay(1)
    seen = 0
    for sym in ASIA_OPEN:
        if f"{sym}:open" not in px:
            return False
        if not px[f"{sym}:open"].get(day, np.nan) > 0:
            continue
        before = px[sym].dropna().index
        before = before[before < day]
        if not len(before) or before[-1] != day - pd.tseries.offsets.BDay(1):
            return False
        seen += 1
    return seen > 0


def walk_forward(f: pd.DataFrame, when: str = "evening", horizon: str = "next", cols: list[str] | None = None,
                 ridge: float | None = None) -> pd.DataFrame:
    """Probability of an up move for every session, each from a model that saw only earlier, finished outcomes.
    Returns columns `p` (NaN before MIN_TRAIN sessions) and `y`; attrs: the last model, for today's reading."""
    cols = cols or columns(f, when, horizon)
    ridge = RIDGE[when] if ridge is None else ridge
    h = HORIZONS[horizon]
    x_all, y_all = f[cols].to_numpy(float), f[f"y_{horizon}"].to_numpy(float)
    p = np.full(len(f), np.nan)
    model: dict[str, Any] = {}
    temp = TEMPERATURE.get((when, horizon), 1.0) if OPEN[0] in cols else 1.0  # measured with the opens only
    for start in range(MIN_TRAIN, len(f), REFIT):
        end = start - h  # rows whose outcome is final by the first forecast of this block
        tx, ty = x_all[:end], y_all[:end]
        mu = np.nanmean(tx, axis=0)
        sd = np.nanstd(tx, axis=0)
        sd[~(sd > 0)] = 1.0
        ok = np.isfinite(ty) & (ty != 0)
        w = _fit(_z(tx[ok], mu, sd), (ty[ok] > 0).astype(float), ridge)
        block = slice(start, min(start + REFIT, len(f)))
        p[block] = 1 / (1 + np.exp(-temp * (np.c_[_z(x_all[block], mu, sd), np.ones(block.stop - block.start)] @ w)))
        model = {"w": w * temp, "mu": mu, "sd": sd, "cols": cols, "trained_to": f.index[end - 1], "rows": int(ok.sum())}
    out = pd.DataFrame({"p": p, "y": y_all}, index=f.index)
    out.attrs["model"] = model
    return out


# ── measurement ──────────────────────────────────────────────
def evaluate(wf: pd.DataFrame, own_r1: pd.Series | None = None, since: str | None = None, until: str | None = None,
             step: int = 1) -> dict[str, Any]:
    """Out-of-sample record of a walk-forward. `step` 5 keeps every fifth forecast, so week-ahead windows do not overlap."""
    d = wf.dropna()
    d = d[d["y"] != 0]
    if since:
        d = d[d.index >= since]
    if until:
        d = d[d.index < until]
    d = d.iloc[::step]
    if len(d) < 30:
        return {"n": len(d)}
    up, call = d["y"] > 0, d["p"] > 0.5
    hit = call == up
    out: dict[str, Any] = {
        "n": len(d), "from": d.index[0].date().isoformat(), "to": d.index[-1].date().isoformat(),
        "hit": float(hit.mean()), "always_up": float(up.mean()), "calls_up": float(call.mean()),
        "brier": float(((d["p"] - up) ** 2).mean()), "brier_base": float(((up.mean() - up) ** 2).mean()),
    }
    if own_r1 is not None:
        same = (own_r1.reindex(d.index) > 0) == up
        out["repeat_today"] = float(same.mean())
    out["tiers"] = []
    for edge in TIERS:  # the calls the model is surer of: how many there are and how often they were right
        m = (d["p"] - 0.5).abs() >= edge
        out["tiers"].append({"edge": edge, "n": int(m.sum()), "share": float(m.mean()),
                             "hit": float(hit[m].mean()) if m.sum() >= 20 else None})
    big = d["y"].abs() >= 0.02
    out["big_days"] = {"n": int(big.sum()), "hit": float(hit[big].mean()) if big.sum() >= 20 else None,
                       "down_share": float((~up[big]).mean()) if big.sum() else None}
    out["by_year"] = [{"year": int(y), "n": len(g), "hit": float(((g["p"] > 0.5) == (g["y"] > 0)).mean()),
                       "always_up": float((g["y"] > 0).mean())} for y, g in d.groupby(d.index.year) if len(g) >= 20]
    return out


def monte_carlo(wf: pd.DataFrame, since: str | None = None, step: int = 1, runs: int = 10_000, block: int = 10,
                seed: int = 7) -> dict[str, Any]:
    """Two Monte Carlo readings of the hit rate. `interval`: resampling the forecast days in blocks (the 5th to 95th
    percentile of the hit rate the same model could have shown). `luck`: shuffling the calls against the outcomes, which
    keeps how often the model says up but breaks any skill; `p_value` = share of shuffles that hit at least as often."""
    d = wf.dropna()
    d = d[d["y"] != 0]
    if since:
        d = d[d.index >= since]
    d = d.iloc[::step]
    n = len(d)
    if n < 60:
        return {"n": n}
    rng = np.random.default_rng(seed)
    call, up = (d["p"] > 0.5).to_numpy(), (d["y"] > 0).to_numpy()
    hit = (call == up).astype(float)
    b = max(1, block // step)
    starts = rng.integers(0, n, size=(runs, int(np.ceil(n / b))))
    idx = ((starts[:, :, None] + np.arange(b)[None, None, :]) % n).reshape(runs, -1)[:, :n]
    boot = hit[idx].mean(axis=1)
    edge = (hit - np.maximum(up.mean(), 1 - up.mean()) * 0 - (up == (up.mean() > 0.5)).astype(float))  # model minus "always the commoner side"
    boot_edge = edge[idx].mean(axis=1)
    shuffled = np.array([(rng.permutation(call) == up).mean() for _ in range(2000)])
    return {"n": n, "hit": float(hit.mean()), "interval": [float(np.quantile(boot, 0.05)), float(np.quantile(boot, 0.95))],
            "edge_over_base": float(edge.mean()), "edge_interval": [float(np.quantile(boot_edge, 0.05)), float(np.quantile(boot_edge, 0.95))],
            "luck_mean": float(shuffled.mean()), "luck_95": float(np.quantile(shuffled, 0.95)),
            "p_value": float((shuffled >= hit.mean()).mean()), "runs": runs}


# ── today's reading ──────────────────────────────────────────
def official_close() -> pd.Series | None:
    """The exchange's own composite closes, where the brief has stored them (Yahoo trails by a session)."""
    path = data.CACHE / "idx_index.parquet"
    if not path.exists():
        return None
    off = pd.read_parquet(path).drop_duplicates("date", keep="last").set_index("date")
    s = pd.to_numeric(off["close"], errors="coerce")
    s.index = pd.DatetimeIndex(s.index)
    return s[s > 0].sort_index()


def _label(p: float, record: dict[str, Any]) -> dict[str, Any]:
    """Words for a probability, with the measured hit rate of calls at least this sure (test period)."""
    edge = abs(p - 0.5)
    tier = max((t for t in record.get("tiers", []) if edge >= t["edge"] and t["hit"] is not None), key=lambda t: t["edge"], default=None)
    side = "Bullish" if p > 0.5 else "Bearish"
    words = "No call" if edge < TIERS[0] else f"Lean {side.lower()}" if edge < TIERS[1] else side if edge < TIERS[3] else f"Strongly {side.lower()}"
    return {"call": words, "side": side.lower(), "p_up": float(p), "tier": tier}


def call_view(px: pd.DataFrame | None = None, close: pd.Series | None = None) -> dict[str, Any]:
    """The direction call for the newest session: per horizon, the evening and the morning probability, what drove
    it, and the out-of-sample record that says how far to trust it. `night_in` is False until a US session newer than
    the last IHSG close exists; before that the morning model is shown for a range of possible US nights."""
    px = download() if px is None else px
    close = official_close() if close is None else close
    f = features(px, close)
    last = f.index[-1]
    spx = px["^GSPC"].dropna()
    night_in = bool(spx.index[-1] >= last)
    opens_in = asia_open_in(px, last)  # until then the 08:45 next-session row is the model without the Asian opens
    r1 = f["e_ihsg_r1"]
    out: dict[str, Any] = {"date": last.date().isoformat(), "close": float(f["close"].iloc[-1]), "night_in": night_in,
                           "asia_open_in": opens_in, "us_bar": spx.index[-1].date().isoformat(), "test_from": TEST_FROM,
                           "horizons": []}
    for key, sessions in HORIZONS.items():
        step = 5 if key == "week" else 1
        row: dict[str, Any] = {"key": key, "sessions": sessions}
        for when in ("evening", "morning"):
            wf = walk_forward(f, when, key, cols=columns(f, when, key, opens_in))
            m = wf.attrs["model"]
            rec = evaluate(wf, r1, since=TEST_FROM, step=step)
            mc = monte_carlo(wf, since=TEST_FROM, step=step)
            x = f[m["cols"]].iloc[-1].to_numpy(float)
            z = _z(x, m["mu"], m["sd"])
            push = m["w"][:-1] * z  # each driver's share of the log-odds today
            order = np.argsort(-np.abs(push))[:5]
            p = float(wf["p"].iloc[-1])
            row[when] = {
                **_label(p, rec), "record": {k: rec[k] for k in ("n", "from", "to", "hit", "always_up", "repeat_today", "brier", "brier_base", "tiers", "big_days", "by_year")},
                "monte_carlo": mc, "edge": bool(mc.get("edge_interval", [0, 0])[0] > 0),
                "drivers": [{"key": m["cols"][j], "push": float(push[j]), "value": None if not np.isfinite(x[j]) else float(x[j])} for j in order],
                "trained_to": m["trained_to"].date().isoformat(), "rows": m["rows"],
            }
            if when == "morning" and key == "next" and not opens_in:  # a what-if for the US night; moot once Asia has opened
                grid = []
                for night in (-0.02, -0.01, 0.0, 0.01, 0.02):  # what the morning model would say after such a US night
                    xs = x.copy()
                    for j, name in enumerate(m["cols"]):
                        if name in ("m_spx", "m_ndx", "m_eem", "m_eido"):
                            xs[j] = night
                        elif name.startswith("m_"):
                            xs[j] = 0.0
                    pn = float(1 / (1 + np.exp(-(np.r_[_z(xs, m["mu"], m["sd"]), 1.0] @ m["w"]))))
                    grid.append({"night_pct": night * 100, **_label(pn, rec)})
                row["if_night"] = grid
        out["horizons"].append(row)
    _tournament(out["horizons"][0], f, last)
    wf = walk_forward(f, "morning", "next", cols=columns(f, "morning", "next", opens_in))
    d = wf.dropna()
    d = d[d.index >= TEST_FROM]
    big = d.reindex(d["y"].abs().sort_values(ascending=False).index[:12])
    nxt = dict(zip(f.index[:-1], f.index[1:], strict=True))
    out["largest_moves"] = [{"date": nxt[i].date().isoformat() if i in nxt else None, "move_pct": float(100 * r.y), "p_up": float(r.p),
                             "called": bool((r.p > 0.5) == (r.y > 0))} for i, r in big.iterrows()]
    return out


def _tournament(row: dict[str, Any], f: pd.DataFrame, last: pd.Timestamp) -> None:
    """Round 12: the live record of the next-session champion and its shadow challengers (brief/tournament.py). A
    challenger that has passed the live promotion rule makes the call; its probability is the one logged for today."""
    from edgewise.brief import challengers, tournament

    try:
        log, y = tournament.read(), challengers.outcomes(f)
        for when in ("evening", "morning"):
            st = tournament.standings(challengers.FAMILY[when], "next", y, log)
            row[when]["tournament"] = st
            row[when]["model"] = "champion"
            mine = log[(log["family"] == st["family"]) & (log["as_of"] == challengers.epoch(last)) & (log["model"] == st["promoted"])]
            if st["promoted"] and len(mine):
                p = float(mine["p_up"].iloc[0])
                row[when].update({**_label(p, {}), "model": st["promoted"]})  # no history tier: its record is the live one
    except Exception:  # noqa: BLE001 - the call still shows without its scorecard
        return


# ── Monte Carlo market simulation ────────────────────────────
def simulate(close: pd.Series, days: int = 21, paths: int = 5000, seed: int = 11, window: int = 2500,
             keep: int = 40, raw: bool = False) -> dict[str, Any]:
    """Filtered historical simulation (Barone-Adesi, Giannopoulos and Vosper 1999): fit GARCH(1,1) to the last `window`
    daily log returns, divide each past return by its day's volatility, then build each future day by drawing one of
    those standardised days at random and scaling it by the volatility the path has reached. Crash days stay in the
    draw, so fat tails and volatility clustering both survive. Drift = the window's own average daily return."""
    from edgewise.quant import stochastic as st

    c = close.dropna()
    r = np.log(c).diff().dropna().to_numpy()[-window:]
    if len(r) < 750:
        raise DataError("The simulation needs at least 750 daily returns.")
    mu = float(r.mean())
    g = st.fit_garch(r)
    h = st.garch_var(r - mu, g["omega"], g["alpha"], g["beta"], g["start"])
    z = (r - mu) / np.sqrt(h[:-1])
    rng = np.random.default_rng(seed)
    draw = z[rng.integers(0, len(z), size=(paths, days))]
    var = np.full(paths, h[-1])
    lr = np.empty((paths, days))
    for d in range(days):
        shock = np.sqrt(var) * draw[:, d]
        lr[:, d] = mu + shock
        var = g["omega"] + g["alpha"] * shock**2 + g["beta"] * var
    level = float(c.iloc[-1]) * np.exp(np.cumsum(lr, axis=1))
    last = float(c.iloc[-1])
    q = np.quantile(level, [0.05, 0.25, 0.5, 0.75, 0.95], axis=0)
    low, high = level.min(axis=1), level.max(axis=1)
    marks = [d for d in (1, 2, 5, 10, 21) if d <= days]
    return ({"_levels": level} if raw else {}) | {  # `raw`: the paths themselves, for callers that ask their own question
        "date": pd.Timestamp(c.index[-1]).date().isoformat(), "close": last, "days": days, "paths": paths, "window": len(r),
        "from": pd.Timestamp(c.index[-len(r)]).date().isoformat(), "drift_pct_day": mu * 100,
        "vol_next_pct": float(np.sqrt(h[-1]) * 100), "vol_usual_pct": float(np.sqrt(g["long_run"]) * 100),
        "bands": {name: [float(v) for v in q[i]] for i, name in enumerate(("p5", "p25", "p50", "p75", "p95"))},
        "at": [{"days": d, "up": float((level[:, d - 1] > last).mean()), "p5": float(q[0, d - 1]), "p50": float(q[2, d - 1]),
                "p95": float(q[4, d - 1]), "down3": float((level[:, d - 1] < last * 0.97).mean()),
                "up3": float((level[:, d - 1] > last * 1.03).mean())} for d in marks],
        "touch": {"down5": float((low <= last * 0.95).mean()), "down10": float((low <= last * 0.90).mean()),
                  "up5": float((high >= last * 1.05).mean())},
        "crash_day": float((lr.min(axis=1) <= np.log(0.95)).mean()),  # a single session of -5% or worse somewhere in the path
        "worst_seen_pct": float((np.exp(r.min()) - 1) * 100), "sample": [[float(v) for v in level[i]] for i in range(min(keep, paths))],
    }


def simulate_check(close: pd.Series, days: int = 5, every: int = 21, since: str = TEST_FROM, paths: int = 2000,
                   window: int = 2500) -> dict[str, Any]:
    """Was the simulation honest in the past? At every `every`-th session since `since` it is rerun on what was known
    then, and the close `days` sessions later is checked against its 5-95% and 25-75% bands (which should hold 90% and
    50% of the time) and against its chance of an up close."""
    c = close.dropna()
    start = int(np.searchsorted(c.index.values, np.datetime64(since)))
    inside90 = inside50 = n = 0
    p_up, went_up = [], []
    for i in range(max(start, 800), len(c) - days, every):
        s = simulate(c.iloc[:i + 1], days=days, paths=paths, seed=i, window=window, keep=0)
        real = float(c.iloc[i + days])
        a = s["at"][-1]
        b = s["bands"]
        inside90 += a["p5"] <= real <= a["p95"]
        inside50 += b["p25"][-1] <= real <= b["p75"][-1]
        p_up.append(a["up"])
        went_up.append(real > float(c.iloc[i]))
        n += 1
    if not n:
        return {"n": 0}
    p, u = np.array(p_up), np.array(went_up, dtype=float)
    return {"n": n, "days": days, "since": since, "inside90": inside90 / n, "inside50": inside50 / n,
            "avg_p_up": float(p.mean()), "went_up": float(u.mean()), "hit": float(((p > 0.5) == (u > 0.5)).mean())}


# ── desk tool (config/tools.yaml → brief.ihsg_call) ──────────
def call_brief() -> dict[str, Any]:
    """The IHSG direction call in a few lines for the desk bots: per horizon the call, the chance of an up close,
    whether the model has a measured edge there, and its out-of-sample hit rate against always saying up."""
    v = call_view()
    rows = []
    for h in v["horizons"]:
        for when in ("evening", "morning"):
            r = h[when]
            rows.append({"horizon": h["key"], "sessions": h["sessions"], "at": "16:30" if when == "evening" else "08:45",
                         "call": r["call"], "p_up": round(r["p_up"], 3), "has_edge": r["edge"],
                         "hit_rate": round(r["record"]["hit"], 3), "always_up": round(r["record"]["always_up"], 3),
                         "calls": r["record"]["n"], "hit_when_this_sure": None if not r["tier"] else r["tier"]["hit"]})
    return {"date": v["date"], "close": v["close"], "us_night_in": v["night_in"], "asia_open_in": v["asia_open_in"], "rows": rows,
            "note": "Only the 08:45 next-session call has a measured edge, and it works through the opening gap. "
                    "Rows with has_edge false are coin flips: report them as such, never as a bias."}
