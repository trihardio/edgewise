"""Build the per-source panel: annotated hourly bars + pc, dATR%, value20, universe flags (U60, U20, WIDE) and the
market proxy M. Cached as pickles in data/results/.../w2_hourly/cache/<source>_panel.pkl."""
from __future__ import annotations

import pickle
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

from data import CACHE, annotate, app_daily_value, daily_from, kb, live_codes, raw_bars

warnings.filterwarnings("ignore")
RANGE = {"live": ("2024-10-01", "2026-11-28"), "kaggle": ("2020-02-01", "2023-01-07")}


def _load(args):
    code, src = args
    df = raw_bars(code, src)
    if df is None or len(df) < 50:
        return code, None, None, None
    a = annotate(df, src)
    d = daily_from(a)
    app = app_daily_value(code)
    j = kb.jumps(df)
    return code, a, d, (app, list(j.index))


def build(src: str) -> dict:
    codes = kb.codes("hourly") if src == "kaggle" else live_codes()
    with Pool(8) as p:
        rows = p.map(_load, [(c, src) for c in codes], chunksize=8)
    bars, daily, app, jumps = {}, {}, {}, {}
    for code, a, d, extra in rows:
        if a is None:
            continue
        bars[code], daily[code] = a, d
        app[code], jumps[code] = extra
    lo, hi = (pd.Timestamp(x) for x in RANGE[src])
    days = sorted({t for d in daily.values() for t in d.index if lo <= t <= hi})
    cal = pd.DatetimeIndex(days)
    # daily value: app daily where present, else hourly sum x median ratio
    hv = pd.DataFrame({c: daily[c]["value_h"] for c in daily}).reindex(cal)
    av = pd.DataFrame({c: (app[c] if app[c] is not None else pd.Series(dtype=float)) for c in daily})
    av = av[~av.index.duplicated()].reindex(cal)
    both = (av > 0) & (hv > 0)
    ratio = float(np.nanmedian((av[both] / hv[both]).to_numpy()))
    missing = [c for c in daily if app[c] is None or not (av[c] > 0).any()]
    val = av.copy()
    for c in missing:
        val[c] = hv[c] * ratio
    val = val.where(val > 0)
    v20 = val.rolling(20, min_periods=15).median().shift(1)  # known at the previous close
    rank = v20.where(v20 >= 1e9).rank(axis=1, ascending=False, method="first")
    pcl = pd.DataFrame({c: daily[c]["close"] for c in daily}).reindex(cal).ffill(limit=5).shift(1)
    u60, u20 = rank <= 60, rank <= 20
    wide = (v20 >= 1e9) & (pcl >= 50)
    out = {}
    for c, a in bars.items():
        d = daily[c]
        a = a[(a["day"] >= lo) & (a["day"] <= hi)].copy()
        if a.empty:
            continue
        a["pc"] = a["day"].map(d["close"].shift(1))
        a["datr"] = a["day"].map(d["atr_pct"].shift(1))
        for k, f in (("v20", v20), ("u60", u60), ("u20", u20), ("wide", wide)):
            a[k] = a["day"].map(f[c]) if c in f else np.nan
        a[["u60", "u20", "wide"]] = a[["u60", "u20", "wide"]].fillna(False).astype(bool)
        if not a["wide"].any():
            continue
        out[c] = a
    # market proxy: median over U60 stocks of close / pc - 1 at each bar time
    parts = [a.loc[a["u60"], ["pc", "close"]].assign(r=lambda x: x["close"] / x["pc"] - 1)["r"] for a in out.values()]
    allr = pd.concat(parts)
    m = allr.groupby(level=0).median()
    for c, a in out.items():
        a["M"] = m.reindex(a.index).to_numpy()
    meta = {"ratio_app_over_hourly": ratio, "fallback_codes": missing, "codes": len(out), "jumps": jumps,
            "u60_days": int(u60.any(axis=1).sum()), "calendar": (str(cal[0].date()), str(cal[-1].date()))}
    return {"bars": out, "meta": meta}


def get(src: str) -> dict:
    f = CACHE / f"{src}_panel.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    CACHE.mkdir(parents=True, exist_ok=True)
    p = build(src)
    f.write_bytes(pickle.dumps(p))
    return p


if __name__ == "__main__":
    for s in ("live", "kaggle"):
        p = get(s)
        m = p["meta"]
        print(s, "codes", m["codes"], "ratio", round(m["ratio_app_over_hourly"], 3), "fallback", len(m["fallback_codes"]),
              "u60 days", m["u60_days"], m["calendar"])
