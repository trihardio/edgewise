"""Round 14.5 B crypto: paths, the extended-bar loaders (shared cache + this folder's extension), the candidate labels.

Read-only outside this folder. The extension (bars after the shared cache's end) lives in ./data/ext/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
EXT = HERE / "data" / "ext"
BV = ROOT / "data" / "cache" / "binance_vision"
RES = ROOT / "data" / "results" / "research"
W2 = ROOT / "scripts" / "research" / "round14" / "w2_crypto_bear"
CUT = pd.Timestamp("2022-01-01", tz="UTC")
LAST_DAY = pd.Timestamp("2026-12-11", tz="UTC")  # last closed daily bar at the fetch (2026-12-12 19:16 UTC)
for p in (str(ROOT / "src"), str(ROOT / "scripts" / "research")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _merge(a: pd.DataFrame | None, b: pd.DataFrame | None) -> pd.DataFrame | None:
    if a is None or a.empty:
        return b
    if b is None or b.empty:
        return a
    a = a.copy()
    a.index = pd.DatetimeIndex(a.index).as_unit("us")
    b = b.copy()
    b.index = pd.DatetimeIndex(b.index).as_unit("us")
    cols = [c for c in a.columns if c in b.columns]
    d = pd.concat([a[cols], b[cols]])
    return d[~d.index.duplicated(keep="first")].sort_index()  # the cache wins on overlap (checked equal in sanity)


def load(sym: str, tf: str) -> pd.DataFrame | None:
    """Spot bars (tf 1d or 1h) of the shared cache plus this folder's extension."""
    f = BV / f"spot_{tf}" / f"{sym}.parquet"
    e = EXT / f"spot_{tf}" / f"{sym}.parquet"
    return _merge(pd.read_parquet(f) if f.exists() else None, pd.read_parquet(e) if e.exists() else None)


def funding(perp: str) -> pd.DataFrame | None:
    """Funding settlements: shared `funding` (else `funding_archive`) plus the extension."""
    a = None
    for d in ("funding", "funding_archive"):
        f = BV / d / f"{perp}.parquet"
        if f.exists():
            a = pd.read_parquet(f)
            break
    e = EXT / "funding" / f"{perp}.parquet"
    out = _merge(a, pd.read_parquet(e) if e.exists() else None)
    if out is not None:
        out.index = pd.DatetimeIndex(out.index).floor("s")
        out = out[~out.index.duplicated(keep="first")]
    return out


# ── candidate labels (PREREG "Candidate labels"): 1 = fast-bear on day t, from closes to t only ──────────────────
def btc_close() -> pd.Series:
    d = load("BTCUSDT", "1d")
    c = d["close"].astype(float)
    c.index = pd.DatetimeIndex(c.index).normalize()
    return c[c.index <= LAST_DAY]


def shared(c: pd.Series) -> pd.Series:
    """The shared label (regime.py / round14 regimes.py): 'bull' / 'mixed' / 'bear' / 'none'."""
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    lab = np.where((c > s200) & (s50 > s200), "bull", np.where((c < s200) & (s50 < s200), "bear", "mixed"))
    return pd.Series(np.where(s200.notna(), lab, "none"), index=c.index)


def _latch(on: np.ndarray, off: np.ndarray) -> np.ndarray:
    st, out = 0, np.zeros(len(on), int)
    for i in range(len(on)):
        if st == 0 and on[i]:
            st = 1
        elif st == 1 and off[i]:
            st = 0
        out[i] = st
    return out


def labels(c: pd.Series, breadth: pd.Series | None = None) -> pd.DataFrame:
    s20, s50, s200 = c.rolling(20).mean(), c.rolling(50).mean(), c.rolling(200).mean()
    out = pd.DataFrame(index=c.index)
    out["L1"] = ((c < s50) & (s20 < s50)).astype(int)
    hi90 = c.rolling(90, min_periods=1).max()
    out["L2"] = _latch((c <= 0.8 * hi90).to_numpy(), (c > s50).fillna(False).to_numpy())
    out["L3"] = (c / c.shift(30) - 1 < -0.15).astype(int)
    lo55, hi55 = c.shift(1).rolling(55).min(), c.shift(1).rolling(55).max()
    out["L4"] = _latch((c < lo55).fillna(False).to_numpy(), (c > hi55).fillna(False).to_numpy())
    lr = np.log(c).diff()
    vol = lr.rolling(20).std()
    med = vol.rolling(365, min_periods=365).median()
    out["L5"] = ((c < s50) & (vol >= med)).astype(int)
    out["L6"] = (c < s200).astype(int)
    out["L7"] = ((c < s50) & (s50 < s50.shift(10))).astype(int)
    if breadth is not None:
        b = breadth.reindex(c.index)
        out["L8"] = (b < 0.30).astype(int)
    # no state before the averages exist: L1/L7 need 50 bars, L5 needs 365+20, L6 200
    out.loc[s50.isna(), ["L1", "L7"]] = 0
    out.loc[med.isna(), "L5"] = 0
    out.loc[s200.isna(), "L6"] = 0
    return out


def _selfcheck() -> None:
    c = pd.Series(np.r_[np.linspace(100, 200, 300), np.linspace(200, 100, 100), np.linspace(100, 160, 100)],
                  index=pd.date_range("2020-01-01", periods=500, tz="UTC"))
    L = labels(c)
    assert L["L1"].iloc[:300].sum() == 0 and L["L1"].iloc[350:400].all()  # falls -> bear, rise -> not
    assert L["L2"].iloc[:300].sum() == 0 and L["L2"].iloc[399] == 1 and L["L2"].iloc[-1] == 0
    assert L["L6"].iloc[399] == 1 and L["L6"].iloc[250] == 0
    # no lookahead: labels of the first 450 days are unchanged when later closes change
    c2 = c.copy()
    c2.iloc[450:] = 1.0
    assert (labels(c2).iloc[:450] == L.iloc[:450]).all().all()


if __name__ == "__main__":
    _selfcheck()
    print("bc selfcheck ok")
