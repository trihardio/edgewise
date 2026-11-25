"""Implied volatility surface from Yahoo's option chains (free, about 15 minutes delayed).

Yahoo's own implied volatilities are computed from last trades and are jagged on thinly traded strikes, so this
module solves for them itself from the bid/ask midpoint:
1. Forward and discount factor per expiry come from put-call parity, fitted across near-the-money strikes
   (call - put = df * (forward - strike)), so no interest rate or dividend yield is assumed.
2. Each out-of-the-money option (puts below the forward, calls above) with a live bid and ask and a spread of at
   most MAX_SPREAD of its midpoint is inverted with Black-76 by bisection.
3. The smile is interpolated onto a fixed moneyness grid (strike / spot).
Yahoo serves those quotes while the US market is open and for some hours after the close, then blanks them until
the next session (seen 2026-11-24: present at 23:30 UTC, gone by 05:40 UTC). So every surface built from live quotes
is saved to data/cache/quant/, and `surface` returns the saved one, marked `live: False`, while Yahoo has none.

Bitcoin and Ether come from Deribit's public API instead (free, no key, one request per coin, quoted around the clock,
so the panel is never empty). Deribit publishes each expiry's forward (`underlying_price`), so step 1 is skipped there;
its prices are in the coin, and price × forward is USD with a discount factor of 1 (`interest_rate` is 0).
"""

from __future__ import annotations

import contextlib
import json
import math
import threading
import time
import uuid
from datetime import UTC, date, datetime
from math import sqrt
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import get_json

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "quant"

# key → (name, source). ^SPX chains on Yahoo lack live two-sided quotes (checked 2026-11-24)
UNDERLYINGS = {"BTC": ("Bitcoin", "Deribit"), "ETH": ("Ether", "Deribit"), "NDX": ("Nasdaq 100", "^NDX")}
DERIBIT = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency"
GRID = np.round(np.arange(0.80, 1.2001, 0.025), 3)  # moneyness; 1.0 is at the money
CRYPTO_GRID = np.round(np.arange(0.60, 1.4001, 0.05), 3)  # BTC's 30-day move is ~3x the Nasdaq's: a wider window
SIGMA_GRID = np.round(np.arange(-1.0, 1.0001, 0.125), 3)  # strikes in standard deviations: ln(K/F) / (ATM vol x sqrt(T))
MIN_DTE, MAX_DTE, MAX_EXPIRIES = 5, 400, 16
ATM_TENORS = (7, 14, 30, 60, 90)
MAX_SPREAD = 0.25  # (ask - bid) / mid: wider quotes say too little about the price
OUTLIER = 0.12  # a strike is dropped when its volatility is over 12% away from the median of its 5 neighbours
SKEW = 0.05  # skew is measured 5% either side of spot
CRYPTO_SKEW = 0.10  # about 0.7 of a 30-day standard deviation for BTC, as 5% is for the Nasdaq
_erf = np.vectorize(math.erf, otypes=[float])


def _cdf(x: np.ndarray) -> np.ndarray:
    return 0.5 * (1 + _erf(x / sqrt(2)))


def black76(fwd: float, strike: np.ndarray, t: float, vol: np.ndarray, df: float, call: np.ndarray) -> np.ndarray:
    sd = vol * sqrt(t)
    d1 = (np.log(fwd / strike) + 0.5 * sd * sd) / sd
    c = df * (fwd * _cdf(d1) - strike * _cdf(d1 - sd))
    return np.where(call, c, c - df * (fwd - strike))  # put by parity


def implied_vol(price: np.ndarray, fwd: float, strike: np.ndarray, t: float, df: float, call: np.ndarray) -> np.ndarray:
    """Black-76 volatility by bisection on [1%, 300%]; NaN where the price is outside what that range can produce."""
    lo, hi = np.full(len(price), 0.01), np.full(len(price), 3.0)
    bad = (price <= black76(fwd, strike, t, lo, df, call)) | (price >= black76(fwd, strike, t, hi, df, call))
    for _ in range(50):
        mid = (lo + hi) / 2
        above = black76(fwd, strike, t, mid, df, call) > price
        hi, lo = np.where(above, mid, hi), np.where(above, lo, mid)
    return np.where(bad, np.nan, (lo + hi) / 2)


def _quoted(df: pd.DataFrame) -> pd.DataFrame:
    q = df[(df["bid"] > 0) & (df["ask"] > df["bid"])][["strike", "bid", "ask"]].copy()
    q["mid"] = (q["bid"] + q["ask"]) / 2
    return q[(q["ask"] - q["bid"]) / q["mid"] <= MAX_SPREAD].set_index("strike")


def forward(calls: pd.DataFrame, puts: pd.DataFrame, spot: float) -> tuple[float, float] | None:
    """(forward, discount factor) from put-call parity near the money, or None when the quotes cannot support a fit.

    Fitted twice: the second pass drops strikes whose residual is over three times the median, since one stale
    quote would otherwise tilt the line."""
    both = pd.DataFrame({"mid_c": calls["mid"], "mid_p": puts["mid"]}).dropna()  # strikes quoted on both sides
    for band in (0.05, 0.12):
        near = both[(both.index > spot * (1 - band)) & (both.index < spot * (1 + band))]
        if len(near) < 4:
            continue
        k, y = near.index.to_numpy(float), (near["mid_c"] - near["mid_p"]).to_numpy(float)
        slope, intercept = np.polyfit(k, y, 1)
        res = np.abs(y - (slope * k + intercept))
        keep = res <= 3 * max(float(np.median(res)), 1e-9)
        if keep.sum() >= 4:
            slope, intercept = np.polyfit(k[keep], y[keep], 1)
        if -1.02 < slope < -0.85:  # a discount factor outside this is not a real one for these maturities
            return float(-intercept / slope), float(-slope)
    return None


def smile(calls: pd.DataFrame, puts: pd.DataFrame, spot: float, dte: int,
          fit: tuple[float, float] | None = None, years: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(moneyness, implied volatility %) of the usable out-of-the-money strikes, sorted by moneyness.
    `fit` = (forward, discount factor) when the venue publishes the forward, else put-call parity finds it.
    `years` = exact time to expiry, else whole days `dte` / 365."""
    c, p = _quoted(calls), _quoted(puts)
    fit = fit or forward(c, p, spot)
    if fit is None:
        return np.array([]), np.array([])
    fwd, df = fit
    otm = pd.concat([p[p.index < fwd].assign(call=False), c[c.index >= fwd].assign(call=True)]).sort_index()
    if otm.empty:
        return np.array([]), np.array([])
    k = otm.index.to_numpy(float)
    t = years if years is not None else max(dte, 1) / 365
    iv = pd.Series(implied_vol(otm["mid"].to_numpy(float), fwd, k, t, df, otm["call"].to_numpy(bool)), k)
    iv = iv.dropna()
    med = iv.rolling(5, center=True, min_periods=3).median()
    iv = iv[(iv - med).abs() <= OUTLIER * med]  # a lone stale quote shows up as a spike between its neighbours
    return iv.index.to_numpy(float) / spot, iv.to_numpy(float) * 100


def grid_iv(m: np.ndarray, iv: np.ndarray, grid: np.ndarray = GRID) -> list[float | None]:
    """Linear interpolation onto the grid; None where the listed strikes do not reach."""
    if len(m) < 4:
        return [None] * len(grid)
    inside = (grid >= m.min()) & (grid <= m.max())
    vals = np.interp(grid, m, iv)
    return [round(float(v), 2) if ok else None for v, ok in zip(vals, inside, strict=True)]


def grid_sigma(m: np.ndarray, iv: np.ndarray, spot: float, fwd: float, t: float,
               grid: np.ndarray = SIGMA_GRID) -> list[float | None]:
    """The smile on standardised moneyness, so expiries of different length share one axis: a strike sits at
    ln(K / forward) / (ATM vol x sqrt(T)) standard deviations, ATM vol being the smile at the forward."""
    none: list[float | None] = [None] * len(grid)
    if len(m) < 4 or t <= 0 or fwd <= 0:
        return none
    k = np.log(m * spot / fwd)
    if not k.min() < 0 < k.max():
        return none
    x = k / (float(np.interp(0.0, k, iv)) / 100 * sqrt(t))
    inside = (grid >= x.min()) & (grid <= x.max())
    return [round(float(v), 2) if ok else None for v, ok in zip(np.interp(grid, x, iv), inside, strict=True)]


def with_sigma(out: dict[str, Any]) -> dict[str, Any]:
    """A surface saved before the sigma axis existed has only the strike grid: derive the sigma rows from it, with the
    spot as the forward (coarser than the live build, which uses every quoted strike and the real forward)."""
    if "sigma" in out:
        return out
    m = np.asarray(out["moneyness"], float)
    rows = []
    for r in out["expiries"]:
        ok = np.array([v is not None for v in r["iv"]])
        iv = np.array([v for v in r["iv"] if v is not None], float)
        t = max(r["dte"], 1) / 365
        rows.append({**r, "fwd": out["spot"], "t": t, "sig": grid_sigma(m[ok], iv, out["spot"], out["spot"], t)})
    return {**out, "sigma": SIGMA_GRID.tolist(), "expiries": rows}


def pick(expiries: list[str], today: date, n: int = MAX_EXPIRIES) -> list[tuple[str, int]]:
    """Up to n expiries between MIN_DTE and MAX_DTE days out, spread evenly across the list."""
    all_ = [(e, (date.fromisoformat(e) - today).days) for e in expiries]
    ok = [x for x in all_ if MIN_DTE <= x[1] <= MAX_DTE]
    if len(ok) <= n:
        return ok
    idx = sorted({round(i * (len(ok) - 1) / (n - 1)) for i in range(n)})
    return [ok[i] for i in idx]


def live(key: str = "NDX") -> dict[str, Any]:
    """The surface from the venue's quotes right now. Raises DataError when there are too few to draw one."""
    if key.upper() not in UNDERLYINGS:
        raise DataError(f"Unknown option underlying '{key[:20]}'. Known: {', '.join(UNDERLYINGS)}.")
    key = key.upper()
    name, source = UNDERLYINGS[key]
    if source == "Deribit":
        spot, rows = _deribit(key)
        if len(rows) < 2:
            raise DataError(f"Deribit returned too few two-sided {key} option quotes to draw a surface.")
        return _summary(key, name, spot, rows, CRYPTO_GRID, CRYPTO_SKEW, "Deribit, live")
    spot, rows = _yahoo(source)
    return _summary(key, name, spot, rows, GRID, SKEW, "Yahoo, 15 min delayed")


def _summary(key: str, name: str, spot: float, rows: list[dict[str, Any]], grid: np.ndarray, skew_at: float,
             source: str) -> dict[str, Any]:
    atm_i, put_i, call_i = (int(np.argmin(np.abs(grid - x))) for x in (1.0, 1 - skew_at, 1 + skew_at))
    near = lambda d: min(rows, key=lambda r: abs(r["dte"] - d))
    atm = [{"dte": r["dte"], "iv": r["iv"][atm_i]} for r in {id(near(d)): near(d) for d in ATM_TENORS}.values()
           if r["iv"][atm_i] is not None]
    m = near(30)
    skew = (None if m["iv"][put_i] is None or m["iv"][call_i] is None
            else {"dte": m["dte"], "pct": round(skew_at * 100), "pts": round(m["iv"][put_i] - m["iv"][call_i], 2)})
    return {"key": key, "name": name, "spot": round(spot, 2), "fetched": int(time.time()), "source": source,
            "moneyness": grid.tolist(), "sigma": SIGMA_GRID.tolist(), "expiries": rows, "atm": atm, "skew": skew}


def _deribit(key: str) -> tuple[float, list[dict[str, Any]]]:
    """(index price, surface rows) from Deribit's book summary. Checked 2026-11-24 on all 11 BTC expiries: Black-76 on
    the bid/ask midpoint × forward lands within 0.15 vol points (median) of Deribit's own `mark_iv` for every expiry
    10 days or more out. Deribit options expire at 08:00 UTC, so time to expiry is exact, not whole days."""
    try:
        res = get_json(DERIBIT, {"currency": key, "kind": "option"}, timeout=20)["result"]
    except (OSError, ValueError, KeyError) as e:
        raise DataError(f"Deribit did not return {key} options ({type(e).__name__}).") from e
    if not res:
        raise DataError(f"Deribit lists no {key} options.")
    q = pd.DataFrame(res)
    parts = q["instrument_name"].str.split("-", expand=True)  # BTC-26MAR27-40000-C
    q["strike"], q["call"] = parts[2].astype(float), parts[3].eq("C")
    q["expiry"] = parts[1].map(lambda s: datetime.strptime(s, "%d%b%y").replace(hour=8, tzinfo=UTC))
    now = datetime.fromtimestamp(int(q["creation_timestamp"].max()) / 1000, UTC)
    spot = float(q["estimated_delivery_price"].iloc[0])  # Deribit's index price
    rows = []
    for expiry, g in sorted(q.groupby("expiry"), key=lambda x: x[0]):
        years = (expiry - now).total_seconds() / (365 * 86400)
        dte = round(years * 365)
        if not MIN_DTE <= dte <= MAX_DTE:
            continue
        fwd = float(g["underlying_price"].iloc[0])
        usd = g.assign(bid=g["bid_price"].fillna(0) * fwd, ask=g["ask_price"].fillna(0) * fwd)
        m, v = smile(usd[usd["call"]], usd[~usd["call"]], spot, dte, fit=(fwd, 1.0), years=years)
        iv = grid_iv(m, v, CRYPTO_GRID)
        if sum(x is not None for x in iv) >= 5:
            rows.append({"date": expiry.date().isoformat(), "dte": dte, "iv": iv, "fwd": round(fwd, 2), "t": years,
                         "sig": grid_sigma(m, v, spot, fwd, years)})
    return spot, rows


def _yahoo(yahoo: str) -> tuple[float, list[dict[str, Any]]]:
    import yfinance as yf

    tk = yf.Ticker(yahoo)
    chosen = pick(list(tk.options), datetime.now(UTC).date())
    if not chosen:
        raise DataError(f"Yahoo lists no option expiries for {yahoo}.")
    spot, rows = None, []
    for i, (expiry, dte) in enumerate(chosen):  # one after another: a yfinance Ticker is not safe across threads
        if i == 3 and not rows:  # the nearest expiries are the most quoted: none usable means quotes are off
            break
        chain = tk.option_chain(expiry)
        spot = spot or float(chain.underlying.get("regularMarketPrice") or 0) or None
        if not spot:
            raise DataError(f"Yahoo gave no spot price for {yahoo}.")
        fit = forward(_quoted(chain.calls), _quoted(chain.puts), spot)
        if fit is None:
            continue
        t = max(dte, 1) / 365
        m, v = smile(chain.calls, chain.puts, spot, dte, fit=fit)
        iv = grid_iv(m, v)
        if sum(x is not None for x in iv) >= 5:
            rows.append({"date": expiry, "dte": dte, "iv": iv, "fwd": round(fit[0], 2), "t": t,
                         "sig": grid_sigma(m, v, spot, fit[0], t)})
    if len(rows) < 2:
        raise DataError(f"Yahoo has no live option quotes for {yahoo} right now. It publishes them while the US market is "
                        "open and for some hours after the close.")
    return spot, rows


def _file(key: str) -> Path:
    return CACHE / f"vol-{key.upper()}.json"


def save(out: dict[str, Any]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f".{uuid.uuid4().hex}.tmp"  # readers never see a half-written file
    tmp.write_text(json.dumps(out, allow_nan=False), encoding="utf-8")
    tmp.replace(_file(out["key"]))


def load(key: str) -> dict[str, Any] | None:
    try:
        return json.loads(_file(key).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def surface(key: str = "NDX") -> dict[str, Any]:
    """Live when the venue has quotes (and saved for later); otherwise the last saved surface, marked `live: False`.
    `fetched` is always the time the quotes were read."""
    try:
        out = live(key)
    except DataError as e:
        saved = load(key) if key.upper() in UNDERLYINGS else None
        if saved is None:
            if UNDERLYINGS.get(key.upper(), ("", ""))[1] == "Deribit":
                raise
            raise DataError(f"{e} Once a surface has been built in that window it is kept here until the next one.") from e
        return {**with_sigma(saved), "live": False}
    save(out)
    return {**out, "live": True}


_watching = False


def start_watch(interval: float = 1800) -> None:
    """Rebuild and save the surface every half hour while the app runs, so one exists for the hours Yahoo has no
    quotes. With quotes off, a pass costs four requests."""
    global _watching
    if _watching:
        return
    _watching = True

    def loop() -> None:
        while True:
            for key, (_, source) in UNDERLYINGS.items():
                if source == "Deribit":  # quoted around the clock: nothing to keep for later
                    continue
                with contextlib.suppress(Exception):
                    save(live(key))
            time.sleep(interval)

    threading.Thread(target=loop, name="quant-vol-watch", daemon=True).start()
