"""Dealer gamma exposure (GEX) by strike from Yahoo's option chains (free; open interest is the prior day's).

Method (SqueezeMetrics, "Gamma Exposure", 2016 rev. 2017; vault note "Gamma Exposure (GEX)"):
  GEX of one strike = gamma x open interest x 100 shares, + for calls and - for puts.
The sign is an ASSUMPTION, not data: the paper assumes investors sell calls and buy puts, so dealers are long call
gamma and short put gamma. Nobody outside the dealers' books can see their real side, and 0DTE flow breaks the
assumption intraday. Here the figure is in dollars per 1% move of the underlying:
  gamma x OI x 100 x S x (0.01 x S)  = the dollar delta dealers must trade if spot moves 1%.
Positive total: hedging sells rallies and buys dips (dampens moves). Negative: hedging chases moves (amplifies them).

Gamma is Black-Scholes with r = q = 0 and each contract's own Yahoo implied volatility (missing or absurd values are
replaced by that expiry's median), so levels are estimates. Yahoo blanks open interest for NDX, QQQ and SPY outside
US hours (seen 2026-11-25 06:12 UTC: zero OI on all three, SPX still had it).

NDX and QQQ therefore read open interest from Nasdaq.com's option-chain JSON first (plain request, answers at all
hours). Checked 2026-11-25 against the OCC's series search (the clearing house): same contracts, 669 of 812 NDX and
146 of 399 QQQ Dec-18 strikes identical; the rest differ by one day's change, because OCC still listed the expired
24-Nov series (older) while Nasdaq had rolled past it. Nasdaq has no implied volatility, so gamma uses the app's saved
NDX surface (quant/vol.py, solved from bid/ask midpoints) by moneyness and days to expiry, or the VXN when there is
no surface. Yahoo is the fallback, and every good snapshot is saved and served, marked `live: False`, when all fail.
"""

from __future__ import annotations

import contextlib
import json
import math
import re
import threading
import time
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant import vol
from edgewise.quant.data import closes, get_json

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "quant"
# key → (name, Yahoo symbol, option roots kept). Other roots are adjusted contracts (odd deliverables, e.g. QQQ 469.78)
UNDERLYINGS = {"SPX": ("S&P 500", "^SPX", ("SPX", "SPXW")), "NDX": ("Nasdaq 100", "^NDX", ("NDX", "NDXP")),
               "QQQ": ("Invesco QQQ", "QQQ", ("QQQ",))}
MIN_CONTRACTS = 500  # fewer strikes with open interest than this is Yahoo's off-hours remnant (NDX showed 222), not a book
MAX_DTE = 60  # gamma sits in the near expiries; a 60-day option has ~1/8 the ATM gamma of a 1-day one
BAND = 0.08  # strikes shown: spot +-8%
SWEEP = 0.10  # zero-gamma is searched for over spot +-10%
IV_OK = (0.03, 3.0)
NASDAQ = "https://api.nasdaq.com/api/quote/{sym}/option-chain"
NASDAQ_CLASS = {"NDX": "index", "QQQ": "etf"}


def gamma(s: np.ndarray | float, k: np.ndarray, t: np.ndarray, iv: np.ndarray) -> np.ndarray:
    """Black-Scholes gamma per share, r = q = 0."""
    sd = iv * np.sqrt(t)
    d1 = (np.log(s / k) + 0.5 * sd * sd) / sd
    return np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (s * sd)


def dollar_gex(s: float, k: np.ndarray, t: np.ndarray, iv: np.ndarray, oi: np.ndarray, sign: np.ndarray) -> np.ndarray:
    """Dollars of underlying dealers trade per 1% move, per contract row (calls +, puts - by assumption)."""
    return gamma(s, k, t, iv) * oi * 100 * s * s * 0.01 * sign


def zero_gamma(spot: float, k: np.ndarray, t: np.ndarray, iv: np.ndarray, oi: np.ndarray, sign: np.ndarray) -> float | None:
    """Spot level where total GEX changes sign, nearest to spot, found by recomputing every gamma at hypothetical
    spots (open interest and volatilities held fixed). None when the total keeps one sign over spot +-10%."""
    grid = np.linspace(spot * (1 - SWEEP), spot * (1 + SWEEP), 201)
    tot = np.array([dollar_gex(float(g), k, t, iv, oi, sign).sum() for g in grid])
    flips = np.nonzero(np.sign(tot[:-1]) * np.sign(tot[1:]) < 0)[0]
    if not len(flips):
        return None
    i = flips[np.argmin(np.abs(grid[flips] - spot))]
    a, b = tot[i], tot[i + 1]  # linear interpolation between the two grid points
    return float(grid[i] + (grid[i + 1] - grid[i]) * a / (a - b))


def chain_rows(tk: Any, today: date, roots: tuple[str, ...]) -> tuple[float, pd.DataFrame]:
    rows, spot = [], None
    for expiry in tk.options:
        dte = (date.fromisoformat(expiry) - today).days
        if dte < 0 or dte > MAX_DTE:
            continue
        ch = tk.option_chain(expiry)
        spot = spot or float(ch.underlying.get("regularMarketPrice") or 0) or None
        for side, df in (("C", ch.calls), ("P", ch.puts)):
            d = df[df["contractSymbol"].str.extract(r"^([A-Z]+)\d", expand=False).isin(roots)]
            d = d[["strike", "openInterest", "impliedVolatility"]].copy()
            d.columns = ["k", "oi", "iv"]
            d["side"], d["expiry"], d["dte"] = side, expiry, dte
            rows.append(d)
    if not rows or not spot:
        raise DataError("Yahoo lists no usable option expiries or spot price.")
    return spot, pd.concat(rows, ignore_index=True)


def surface_iv(k: np.ndarray, dte: np.ndarray, spot: float) -> tuple[np.ndarray, str]:
    """Implied vol per contract from the saved NDX surface (moneyness x days, clamped at the edges), or the VXN."""
    s = vol.load("NDX")
    rows = []
    for e in (s or {}).get("expiries", []):
        v = np.array([np.nan if x is None else x for x in e["iv"]], float)
        ok = ~np.isnan(v)
        if ok.sum() >= 2:
            rows.append((e["dte"], np.array(s["moneyness"])[ok], v[ok] / 100))
    if not rows:
        return np.full(len(k), float(closes("^VXN").iloc[-1]) / 100), "IV = VXN (no saved surface)"
    per = np.array([np.interp(k / spot, g, v) for _, g, v in rows])  # one smile per saved expiry
    days = np.array([d for d, _, _ in rows], float)
    iv = np.array([np.interp(dte[j], days, per[:, j]) for j in range(len(k))])
    return iv, "IV from the saved NDX surface"


def nasdaq_rows(key: str, today: date, roots: tuple[str, ...]) -> tuple[float, pd.DataFrame, str]:
    """Open interest by strike from Nasdaq.com; expiry and root come from the OCC symbol in each row's link."""
    d = get_json(NASDAQ.format(sym=key), {"assetclass": NASDAQ_CLASS[key], "limit": 10000, "fromdate": today.isoformat(),
                                          "todate": (today + timedelta(days=MAX_DTE)).isoformat(), "excode": "oprac",
                                          "callput": "callput", "money": "all", "type": "all"})["data"]
    px = re.search(r"[\d,]+\.\d+", d.get("lastTrade") or "")
    if not px:
        raise DataError(f"Nasdaq gave no {key} price.")
    spot = float(px.group().replace(",", ""))

    def num(v: str | None) -> float:
        return float(v.replace(",", "")) if v and v.replace(",", "").replace(".", "").isdigit() else 0.0

    rows = []
    for r in d["table"]["rows"] or []:
        m = re.search(r"/([a-z]+)-*(\d{6})c(\d{8})$", r.get("drillDownURL") or "")
        if not m or m.group(1).upper() not in roots:
            continue
        y = m.group(2)
        exp = date(2000 + int(y[:2]), int(y[2:4]), int(y[4:]))
        k = int(m.group(3)) / 1000
        rows += [(k, num(r["c_Openinterest"]), "C", exp.isoformat(), (exp - today).days),
                 (k, num(r["p_Openinterest"]), "P", exp.isoformat(), (exp - today).days)]
    df = pd.DataFrame(rows, columns=["k", "oi", "side", "expiry", "dte"])
    df = df[df["oi"] > 0].reset_index(drop=True)
    df["iv"], how = surface_iv(df["k"].to_numpy(float), df["dte"].to_numpy(float), spot)
    return spot, df, f"Nasdaq.com option chain, OI from the prior close; {how}"


def build(df: pd.DataFrame, spot: float) -> dict[str, Any]:
    """Strike profile, totals and levels from contract rows (k, oi, iv, side, expiry, dte)."""
    df = df[df["oi"].fillna(0) > 0].copy()
    if len(df) < MIN_CONTRACTS:
        raise DataError("Yahoo shows too little open interest right now (it blanks it for most US underlyings outside "
                        "US hours).")
    ok = df["iv"].between(*IV_OK)
    med = df[ok].groupby("expiry")["iv"].median()
    df["iv"] = df["iv"].where(ok, df["expiry"].map(med)).fillna(df.loc[ok, "iv"].median() if ok.any() else 0.2)
    # shortcut: a 0DTE contract gets a full day to expiry; intraday time decay would sharpen its gamma near spot
    t = np.maximum(df["dte"].to_numpy(float), 1.0) / 365
    k, iv, oi = df["k"].to_numpy(float), df["iv"].to_numpy(float), df["oi"].to_numpy(float)
    sign = np.where(df["side"].to_numpy() == "C", 1.0, -1.0)
    df["gex"] = dollar_gex(spot, k, t, iv, oi, sign)
    near = df[(df["k"] >= spot * (1 - BAND)) & (df["k"] <= spot * (1 + BAND))]
    by = near.groupby(["k", "side"])["gex"].sum().unstack(fill_value=0.0).reindex(columns=["C", "P"], fill_value=0.0)
    ois = near.groupby(["k", "side"])["oi"].sum().unstack(fill_value=0.0).reindex(columns=["C", "P"], fill_value=0.0)
    calls, puts = df[df["side"] == "C"], df[df["side"] == "P"]
    cw = calls.groupby("k")["gex"].sum()
    pw = puts.groupby("k")["gex"].sum()
    return {
        "spot": spot, "total": float(df["gex"].sum()), "calls": float(calls["gex"].sum()), "puts": float(puts["gex"].sum()),
        "zero_gamma": zero_gamma(spot, k, t, iv, oi, sign),
        "call_wall": float(cw.idxmax()) if len(cw) else None, "put_wall": float(pw.idxmin()) if len(pw) else None,
        "top_oi": [float(x) for x in df.groupby("k")["oi"].sum().nlargest(5).index],
        "expiries": int(df["expiry"].nunique()), "contracts": len(df),
        "strikes": [{"k": float(s), "call": float(r["C"]), "put": float(r["P"]),
                     "oi_call": float(ois.loc[s, "C"]), "oi_put": float(ois.loc[s, "P"])} for s, r in by.iterrows()],
    }


def live(key: str) -> dict[str, Any]:
    import yfinance as yf

    key = key.upper()
    name, yahoo, roots = UNDERLYINGS[key]
    today = datetime.now(UTC).date()
    out = None
    if key in NASDAQ_CLASS:
        try:
            spot, df, source = nasdaq_rows(key, today, roots)
            out = build(df, spot)
        except (DataError, OSError, ValueError, KeyError, TypeError):
            out = None  # Nasdaq down or changed: Yahoo below
    if out is None:
        spot, df = chain_rows(yf.Ticker(yahoo), today, roots)
        source, out = "Yahoo option chains, OI from the prior close", build(df, spot)
    return {"key": key, "name": name, "fetched": int(datetime.now(UTC).timestamp()), "source": source, **out}


def _file(key: str) -> Path:
    return CACHE / f"gex-{key.upper()}.json"


def load(key: str) -> dict[str, Any] | None:
    try:
        return json.loads(_file(key).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def profile(key: str = "NDX") -> dict[str, Any]:
    """Live when Yahoo has open interest (and saved); otherwise the last saved profile, marked `live: False`."""
    try:
        out = live(key)
    except DataError as e:
        saved = load(key)
        if saved is None:
            raise DataError(f"{e} A profile is kept once one has been read during US hours.") from e
        return {**saved, "live": False}
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f".{uuid.uuid4().hex}.tmp"  # readers never see a half-written file
    tmp.write_text(json.dumps(out, allow_nan=False), encoding="utf-8")
    tmp.replace(_file(key))
    return {**out, "live": True}


_watching = False


def start_watch(interval: float = 1800) -> None:
    """Re-read every underlying each half hour while the app runs, so a US-hours book is saved for the night.
    Off-hours a pass is one chain read per underlying that fails the minimum and keeps the saved file."""
    global _watching
    if _watching:
        return
    _watching = True

    def loop() -> None:
        while True:
            for key in UNDERLYINGS:
                with contextlib.suppress(Exception):
                    profile(key)
            time.sleep(interval)

    threading.Thread(target=loop, name="gex-watch", daemon=True).start()
