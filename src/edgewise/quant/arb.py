"""Arbitrage on free data: the numbers behind Quant → Arbitrage (added 2026-12-05, round 9).

- pair(): a two-leg spread drawn the way the IDX pairs test drew it (vault "2026-11-27 Time-series tests on IDX",
  Q4): hedge ratio and Engle-Granger p fitted on 2018-2023, the same ratio carried into 2024 on, and the Engle-Granger
  p over the two years to each date, so you can see cointegration come and go. Vault: "Cointegration and Pairs",
  "Statistical Arbitrage".
- credit(): the link capital structure arbitrage trades, credit against equity. Moody's Baa yield minus the 10-year
  Treasury (FRED BAA10Y, daily from 1986; ICE's high-yield spread keeps only three years on FRED) against the S&P 500,
  weekly, with the correlation of the spread's change and the index's return at leads and lags. Vault: "Capital
  Structure Arbitrage".
Descriptive only: nothing here is a trade signal.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint

from edgewise.data.market import DataError
from edgewise.quant.risk import _day, _pts

FORM = ("2018-01-01", "2023-12-31")  # the fit window of the IDX pairs test
PAIRS: dict[str, tuple[str, str, str]] = {  # key: (y leg, x leg, label); Quant asset keys or IDX tickers
    "BBCA-BBRI": ("IDX:BBCA", "IDX:BBRI", "BBCA / BBRI (banks)"),
    "PTBA-ITMG": ("IDX:PTBA", "IDX:ITMG", "PTBA / ITMG (coal)"),
    "EXCL-ISAT": ("IDX:EXCL", "IDX:ISAT", "EXCL / ISAT (telecoms)"),
    "XAU-XAG": ("XAU", "XAG", "Gold / Silver"),
    "NQ-ES": ("NQ", "ES", "Nasdaq 100 / S&P 500"),
    "BTC-ETH": ("BTC", "ETH", "Bitcoin / Ethereum"),
}


def pair(y: pd.Series, x: pd.Series, roll: int = 504, every: int = 5) -> dict[str, Any]:
    """Spread = log y - b log x - a, b and a by OLS on FORM. Bands are the fit window's mean ± 2 sd."""
    d = pd.concat({"y": np.log(_day(y)), "x": np.log(_day(x))}, axis=1).dropna().loc["2016-01-01":]
    f = d.loc[FORM[0]:FORM[1]]
    if len(f) < 500:
        raise DataError("The pair needs both legs through 2018-2023.")
    b, a = np.polyfit(f["x"], f["y"], 1)
    spread = (d["y"] - b * d["x"] - a) * 100  # log %, so a 1-point move is about 1% of the pair
    mu, sd = float(spread.loc[f.index].mean()), float(spread.loc[f.index].std())
    after = d.loc[pd.Timestamp(FORM[1]) + pd.Timedelta(days=1):]
    outside = lambda s: float((abs(s - mu) > 2 * sd).mean())
    ends = list(range(roll, len(d), every)) + [len(d)]  # the last session always gets a test
    p_roll = pd.Series({d.index[i - 1]: coint(d["y"].iloc[i - roll:i], d["x"].iloc[i - roll:i])[1] for i in ends})
    z = (spread - spread.rolling(60).mean()) / spread.rolling(60).std()  # the test's entry signal, ±2 in, 0 out
    return {
        "beta": float(b), "fit": {"from": f.index[0].date().isoformat(), "to": f.index[-1].date().isoformat()},
        "p_fit": float(coint(f["y"], f["x"])[1]),
        "p_after": float(coint(after["y"], after["x"])[1]) if len(after) >= 120 else None,
        "band": {"mean": mu, "sd": sd}, "outside_fit": outside(spread.loc[f.index]),
        "outside_after": outside(spread.loc[after.index]) if len(after) else None,
        "spread": _pts(spread, nd=2), "p_roll": _pts(p_roll, nd=3), "roll_sessions": roll,
        "share_coint": float((p_roll < 0.05).mean()), "now": {"spread": float(spread.iloc[-1]), "z": float(z.iloc[-1])},
        "asof": d.index[-1].date().isoformat(),
    }


def credit(spread: pd.Series, equity: pd.Series, lags: int = 4) -> dict[str, Any]:
    """Weekly (Friday) spread change in bp against the index's weekly % return. Lag k > 0: the spread moved k weeks
    before the index; k < 0: after it. ±2/√n is the band a zero correlation stays inside 95% of the time."""
    spread, equity = _day(spread), _day(equity)
    w = pd.concat({"s": spread.resample("W-FRI").last(), "e": equity.resample("W-FRI").last()}, axis=1).dropna()
    d = pd.concat({"ds": w["s"].diff() * 100, "re": w["e"].pct_change() * 100}, axis=1).dropna()
    if len(d) < 260:
        raise DataError("The credit read needs five years of weekly data.")
    s = spread
    peak = s.idxmax()
    return {
        "since": d.index[0].date().isoformat(), "asof": s.index[-1].date().isoformat(), "n": len(d),
        "lags": [{"k": k, "corr": float(d["ds"].corr(d["re"].shift(-k)))} for k in range(-lags, lags + 1)],
        "band": 2 / np.sqrt(len(d)),
        "now": float(s.iloc[-1]), "median": float(s.median()), "pct_now": float((s <= s.iloc[-1]).mean()),
        "peak": {"date": peak.date().isoformat(), "value": float(s.loc[peak])},
        "spread": _pts(w["s"], nd=2),
    }
