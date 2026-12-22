"""Named X2 signal gates and size rules used by pass candidates. Each one is added here before the pass that names
it runs, and is described in PASSES.md. Gates read only the coin's daily bars up to the signal day (causal).
Gate signature: fn(d: daily bars, age: listing age per day) -> bool array (True = the signal may fire)."""
from __future__ import annotations

import numpy as np
import pandas as pd

import core

GATES = core.GATES
SIZERS: dict = {}


def _no_mixed(d: pd.DataFrame, age: np.ndarray) -> np.ndarray:
    """Pass 1 X2-p1a: no signal when the round 14 regime label of the signal day is "mixed" (the label is known at the end
    of its day, round 14 regimes_crypto.csv, so it is known at the signal close)."""
    reg = core._reg()["regime"].reindex(d.index).fillna("none").to_numpy(object)
    return reg != "mixed"


GATES["no_mixed"] = _no_mixed


def _tilt_s(t: pd.DataFrame) -> np.ndarray:
    """Pass 1 X2-p1d: risk weight 1.3 when the stop is within 15% of the entry, 0.7 when wider than 24%, else 1."""
    S = t["S"].to_numpy(float)
    return np.where(S <= 0.15, 1.3, np.where(S > 0.24, 0.7, 1.0))


SIZERS["tilt_S"] = _tilt_s


def _tilt_s2(t: pd.DataFrame) -> np.ndarray:
    """Pass 2 X2-p2d: as tilt_S with the wide-stop weight cut to 0.4 (S <= 15%: 1.3; S > 24%: 0.4; else 1)."""
    S = t["S"].to_numpy(float)
    return np.where(S <= 0.15, 1.3, np.where(S > 0.24, 0.4, 1.0))


SIZERS["tilt_S2"] = _tilt_s2


def _vol_ok(d: pd.DataFrame, age: np.ndarray) -> np.ndarray:
    """Pass 3 X2-p3a: the signal day's quote volume is at least half the mean of the 5 days before it (a quiet down
    day, attention already gone, earned about 0R on choose)."""
    q = d["quote_volume"]
    base = q.shift(1).rolling(5, min_periods=1).mean()
    return (q >= 0.5 * base).fillna(False).to_numpy(bool)


GATES["vol_ok"] = _vol_ok


def _tilt_s_ret1(t: pd.DataFrame) -> np.ndarray:
    """Pass 3 X2-p3e: tilt_S x 1.25 when the signal day fell less than 3%, x 0.92 otherwise (mean factor about 1)."""
    return _tilt_s(t) * np.where(t["ret1"].to_numpy(float) > -0.03, 1.25, 0.92)


SIZERS["tilt_S_ret1"] = _tilt_s_ret1


def _tilt_s_age(t: pd.DataFrame) -> np.ndarray:
    """Pass 4 X2-p4c: tilt_S x 1.15 for signals at age 10-14, x 0.7 at age 20-24, else x 1."""
    a = t["age"].to_numpy(float)
    return _tilt_s(t) * np.where(a <= 14, 1.15, np.where(a >= 20, 0.7, 1.0))


SIZERS["tilt_S_age"] = _tilt_s_age
