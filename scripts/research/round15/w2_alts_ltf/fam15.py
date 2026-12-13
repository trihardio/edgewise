"""F1 (BTC-impulse lead-lag) and F2 (volume shock with taker flow) signals per coin, PREREG.md. 15m bars (F1 V06 on
1h). Every feature at bar t uses bars up to and including t (closed at decision time); beta uses hours closed at or
before bar t's open."""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C

W15, W1H = 672, 168


def bars_dict(d: pd.DataFrame) -> dict:
    return {"o": d["open"].to_numpy(float), "h": d["high"].to_numpy(float), "l": d["low"].to_numpy(float),
            "c": d["close"].to_numpy(float), "tick": C.tick_proxy(d), "seg": d["seg"].to_numpy(),
            "t": d.index.asi8}


def load1h_grid(sym: str) -> pd.DataFrame | None:
    """1h bars on a full grid per contiguous segment, like common.load15."""
    d = C.load1h(sym)
    if d is None or d.empty:
        return None
    d = d[(d.index >= C.START - pd.Timedelta("40D"))]
    if d.empty:
        return None
    gap = d.index.to_series().diff() > pd.Timedelta("1D")
    seg_id = gap.cumsum().to_numpy()
    parts = []
    for s in np.unique(seg_id):
        x = d[seg_id == s]
        y = x.reindex(pd.date_range(x.index[0], x.index[-1], freq="1h"))
        y["filled"] = y["close"].isna()
        y["close"] = y["close"].ffill()
        for col in ("open", "high", "low"):
            y[col] = y[col].fillna(y["close"])
        y[["volume", "quote_volume"]] = y[["volume", "quote_volume"]].fillna(0.0)
        y["seg"] = s
        parts.append(y)
    return pd.concat(parts)


def features(d: pd.DataFrame, btc: pd.DataFrame, beta: pd.DataFrame, W: int) -> pd.DataFrame:
    seg = d["seg"].to_numpy()
    first = np.r_[True, seg[1:] != seg[:-1]]
    pos = d.groupby("seg").cumcount().to_numpy()
    r = np.log(d["close"]).diff()
    r[first] = np.nan
    sd = r.shift(1).rolling(W, min_periods=int(W * 0.9)).std()
    b = btc.reindex(d.index)
    rb = np.log(btc["close"]).diff()
    sdb = rb.shift(1).rolling(W, min_periods=int(W * 0.9)).std()
    rb4 = np.log(btc["close"] / btc["close"].shift(4))
    lqv = np.log(d["quote_volume"].where(d["quote_volume"] > 0))
    mu = lqv.shift(1).rolling(W, min_periods=int(W * 0.75)).mean()
    sv = lqv.shift(1).rolling(W, min_periods=int(W * 0.75)).std()
    rng = (d["high"] - d["low"])
    f = pd.DataFrame({
        "r": r, "sd": sd, "rb": rb.reindex(d.index), "sdb": sdb.reindex(d.index), "rb4": rb4.reindex(d.index),
        "vz": (lqv - mu) / sv, "tau": d["taker"], "cl": ((d["close"] - d["low"]) / rng).where(rng > 0),
        "up_x": d["high"] / d["open"] - 1, "dn_x": 1 - d["low"] / d["open"],
        "beta": C.asof(beta["beta"], d.index).to_numpy(),
    }, index=d.index)
    f["warm"] = pos >= W
    f["filled"] = d["filled"].to_numpy()
    f["btc_ok"] = b["close"].notna().to_numpy() & ~b["filled"].fillna(True).to_numpy().astype(bool)
    return f


def f1_signals(f: pd.DataFrame, d: pd.DataFrame, k: float, gmin: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    zb = f["rb"] / f["sdb"]
    m = f["beta"] * f["rb"]
    cfrac = f["r"] / m
    g = m - f["r"]
    base = f["valid"]
    lo = base & (zb >= k) & (cfrac <= 0.3) & (g >= gmin)
    sh = base & (zb <= -k) & (cfrac <= 0.3) & (-g >= gmin)
    sig = (lo | sh).to_numpy()
    idx = np.flatnonzero(sig)
    side = np.where(lo.to_numpy()[idx], 1.0, -1.0)
    dist = (g.abs() * d["close"]).to_numpy()[idx]
    return idx, side, dist


def f2_signals(f: pd.DataFrame, d: pd.DataFrame, kind: str, vz: float = 4) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    flat = (f["rb"] / f["sdb"]).abs().le(1) & f["rb4"].abs().le(2 * f["sdb"])
    z = f["r"] / f["sd"]
    base = f["valid"] & flat & (f["vz"] >= vz)
    if kind == "c":
        lo = base & (z >= 3) & (f["tau"] >= 0.60) & (f["cl"] >= 0.7)
        sh = base & (z <= -3) & (f["tau"] <= 0.40) & (f["cl"] <= 0.3)
    else:
        sh = base & (f["tau"] >= 0.60) & (f["up_x"] >= 3 * f["sd"]) & (f["cl"] <= 0.3)
        lo = base & (f["tau"] <= 0.40) & (f["dn_x"] >= 3 * f["sd"]) & (f["cl"] >= 0.7)
    lo, sh = lo.to_numpy(), sh.to_numpy()
    idx = np.flatnonzero(lo | sh)
    side = np.where(lo[idx], 1.0, -1.0)
    c, h, l = d["close"].to_numpy()[idx], d["high"].to_numpy()[idx], d["low"].to_numpy()[idx]
    dist = np.where(side > 0, np.maximum(c - l, 0.006 * c), np.maximum(h - c, 0.006 * c))
    mid = (h + l) / 2
    lim_off = side * (c - mid)
    return idx, side, dist, lim_off


def prepare(sym: str, tf: str = "15m") -> tuple[pd.DataFrame, pd.DataFrame, dict] | None:
    d = C.load15(sym) if tf == "15m" else load1h_grid(sym)
    h1 = C.load1h(sym)
    if d is None or h1 is None:
        return None
    btc = C.btc15() if tf == "15m" else C.btc1h().assign(filled=False, seg=0)
    W = W15 if tf == "15m" else W1H
    f = features(d, btc, C.hourly_beta(h1), W)
    mem = C.member_mask(sym, d.index)
    f["valid"] = (mem & f["warm"].to_numpy() & ~f["filled"].to_numpy() & f["btc_ok"].to_numpy()
                  & (d.index >= C.START) & (d["quote_volume"].to_numpy() > 0))
    return d, f, bars_dict(d)
