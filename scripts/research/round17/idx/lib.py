"""Round 17 IDX lab: wide daily matrices, cut at the seal, and the features. Design loads never read a sealed row:
the parquet filter drops them before they reach memory. `load(sealed=True)` is called once, by sealed.py, after FREEZE.md."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
W1 = ROOT / "scripts/research/round14/w1_idx_bear"
sys.path.insert(0, str(W1))
SEAL = pd.Timestamp("2020-01-01")
BUY_FEE, SELL_FEE = 0.0015, 0.0025


def tick(p):
    p = np.asarray(p, float)
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25).astype(float)


def load(sealed: bool = False) -> dict:
    """Wide frames (session x stock), float32. C/O/H/L dividend- and split-adjusted; R = split-adjusted only (for ticks and
    traded value; the adjusted close where Yahoo's raw file has no row). V volume. X = IHSG close."""
    flt = None if sealed else [("day", "<", SEAL)]
    p = pd.read_parquet(W1 / "cache/panel.parquet", filters=flt)
    p = p[(p.high >= p.low) & (p.close > 0)]
    r = pd.read_parquet(W1 / "cache/divs.parquet", filters=flt)
    n = p.groupby("day").sym.nunique()
    days = n.index[n >= 10]                       # drops stray holiday rows
    out = {}
    for k, col in dict(O="open", H="high", L="low", C="close", V="volume").items():
        out[k] = p.pivot(index="day", columns="sym", values=col).reindex(days).astype("float32")
    syms = out["C"].columns
    raw = r.drop_duplicates(["day", "sym"]).pivot(index="day", columns="sym", values="close_raw").reindex(index=days, columns=syms)
    out["R"] = raw.where(raw > 0).fillna(out["C"]).where(out["C"].notna()).astype("float32")
    dv = r.drop_duplicates(["day", "sym"]).pivot(index="day", columns="sym", values="dividend").reindex(index=days, columns=syms)
    out["D"] = dv.fillna(0).astype("float32")
    x = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", usecols=["time", "close"])
    x.index = pd.to_datetime(x.time).dt.tz_convert(None).dt.normalize()
    x = x.close if sealed else x.close[x.index < SEAL]
    out["X"] = x.reindex(days, method="ffill")
    if not sealed:
        assert out["C"].index.max() < SEAL
    return out


def feats(m: dict) -> dict:
    """Everything known at the close of each session."""
    C, O, H, L, V, R = (m[k] for k in "COHLVR")
    traded = C.notna()
    Cf = C.ffill(limit=60)
    ret = Cf / Cf.shift(1) - 1
    val = (R * V).fillna(0)
    f = {}
    age = traded.cumsum()
    f["val20"] = val.rolling(20, min_periods=20).mean()
    active = traded.rolling(20, min_periods=20).mean()
    base = traded & (active >= 0.9) & (age >= 60) & (R >= 60)
    m["liq"] = base & (f["val20"] >= 5e9)
    m["mid"] = base & (f["val20"] >= 1e9) & (f["val20"] < 5e9)
    for n in (5, 21, 63, 126, 252):
        f[f"mom{n}"] = Cf / Cf.shift(n) - 1
    f["rev1"] = ret
    f["mom12_1"] = Cf.shift(21) / Cf.shift(252) - 1
    f["mom6_1"] = Cf.shift(21) / Cf.shift(126) - 1
    f["hi52"] = Cf / Cf.rolling(250, min_periods=200).max()
    f["ma200"] = Cf / Cf.rolling(200, min_periods=180).mean() - 1
    f["vol20"] = ret.rolling(20, min_periods=15).std()
    f["vol60"] = ret.rolling(60, min_periods=50).std()
    f["vol250"] = ret.rolling(250, min_periods=200).std()
    f["max21"] = ret.rolling(21, min_periods=15).max()
    xr = m["X"].pct_change()
    cov = ret.mul(xr, axis=0).rolling(250, min_periods=200).mean() - ret.rolling(250, min_periods=200).mean().mul(xr.rolling(250, min_periods=200).mean(), axis=0)
    beta = cov.div(xr.rolling(250, min_periods=200).var(), axis=0)
    f["beta"] = beta
    f["resmom"] = (ret - beta.mul(xr, axis=0)).rolling(231, min_periods=180).sum().shift(21) / f["vol250"].shift(21)
    f["volshock"] = val.rolling(5).mean() / val.shift(5).rolling(60, min_periods=50).mean()
    f["vshock1"] = val / f["val20"].shift(1)
    f["illiq"] = (ret.abs() / (val / 1e9).where(val > 0)).rolling(20, min_periods=15).mean()
    f["cloc"] = ((C - L) / (H - L).where(H > L)).fillna(0.5)
    f["cloc20"] = f["cloc"].rolling(20, min_periods=15).mean()
    f["price"] = R
    f["dy"] = m["D"].rolling(250, min_periods=200).sum() / R
    f["smooth"] = f["mom252"] / f["vol250"]
    up = (ret > 0).astype("float32").rolling(250, min_periods=200).mean() - (ret < 0).astype("float32").rolling(250, min_periods=200).mean()
    f["fip"] = up * np.sign(f["mom12_1"])         # continuity of the trend (information discreteness, sign flipped)
    m["ret"], m["Cf"] = ret, Cf
    m2 = Cf.rolling(50, min_periods=45).mean()
    ok = traded & m2.notna()
    m["br50"] = ((Cf > m2) & ok).sum(axis=1) / ok.sum(axis=1).clip(lower=1)
    X = m["X"]
    m["bull"] = (X > X.rolling(200).mean()) & (X.rolling(50).mean() > X.rolling(200).mean())
    m["x200"] = X > X.rolling(200).mean()
    return {k: v.astype("float32") for k, v in f.items()}


def cost(m) -> pd.DataFrame:
    """One tick as a share of price, per stock-day."""
    return pd.DataFrame(tick(m["R"].ffill().to_numpy()), m["R"].index, m["R"].columns) / m["R"].ffill()


def odd(idx) -> np.ndarray:
    return np.isin(pd.DatetimeIndex(idx).quarter, (1, 3))
