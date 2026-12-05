"""Stage 1 (mechanics, no returns): price events on Binance USDT-M perp 1 h bars, training + validation only.

Definitions (D-094's, plus a 4 h dump and a pump start for P2; fixed before any return was computed). Per coin and
closed 1 h bar t, on a full hourly grid (a missing bar makes every window that spans it NaN), v = base volume (the
app's live perp klines fill `volume` with the base volume, so every rule below is a DSL expression on `volume`):
  r1, r4, r24      close[t] / close[t-k] - 1
  rvol1            v[t] / mean(v[t-23..t])                          = rvol(24)
  rvol4            mean(v[t-3..t]) / mean(v[t-171..t-4])            = sma(volume,4) / prev(sma(volume,168),4)
  rvol24           mean(v[t-23..t]) / mean(v[t-191..t-24])          = sma(volume,24) / prev(sma(volume,168),24)
  value24          sum(close*v over t-23..t) >= $1M for every event  = sma(close*volume,24) >= 1e6/24
  PUMP24   r24 >= +30% and rvol24 >= 3          (slow pump, D-094 V1)
  SPIKE1   r1 >= +10% and rvol1 >= 5             (fast pump, D-094 V2)
  DROP1    r1 <= -10% and rvol1 >= 5             (fast dump, D-094 V3)
  DROP4    r4 <= -15% and rvol4 >= 3             (4 h dump)
  START    r1 >= +5% and rvol1 >= 4 and |close[t-1] / close[t-25] - 1| <= 8%   (a pump's first hour after a quiet day)
  Fresh: an event needs its raw rule false on each of the 72 bars before (DSL: not highest(prev(rule,1),72) > 0),
  so a run of qualifying hours counts once, at its first hour.
A coin counts only in months it is in the point-in-time perp list (perp_members_9999, built before each month).

Writes OUT/events.parquet and OUT/needed_days.json (coin -> UTC dates of metrics files needed: from t - 30 h to
t + 14 h for every event, enough for 24 h look-backs and a 12-bar wait).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

COOL = 72


def features(d: pd.DataFrame) -> pd.DataFrame:
    g = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="1h", tz="UTC"))
    c, qv = g["close"], g["volume"]
    f = pd.DataFrame(index=g.index)
    f["o"], f["h"], f["l"], f["c"], f["qv"] = g["open"], g["high"], g["low"], c, qv
    for k in (1, 4, 24):
        f[f"r{k}"] = c / c.shift(k) - 1
    f["rvol1"] = qv / qv.rolling(24, min_periods=24).mean()
    f["rvol4"] = qv.rolling(4, min_periods=4).sum() / (qv.shift(4).rolling(168, min_periods=168).sum() / 42)
    f["rvol24"] = qv.rolling(24, min_periods=24).sum() / (qv.shift(24).rolling(168, min_periods=168).sum() / 7)
    f["value24"] = (c * qv).rolling(24, min_periods=24).sum()
    f["pre24"] = c.shift(1) / c.shift(25) - 1
    return f


def fresh(raw: pd.Series) -> np.ndarray:
    """raw[t] and raw false on t-72..t-1 (NaN windows count as false, as the DSL's comparisons do)."""
    r = raw.fillna(False).astype(float)
    before = r.shift(1).rolling(COOL, min_periods=COOL).max()
    return (r.to_numpy() > 0) & (before.to_numpy() == 0)


def main() -> None:
    mem = lib.members(9999)
    coins = sorted(set().union(*mem.values()))
    rows = []
    for s in coins:
        d = lib.perp_1h(s)
        if d is None or len(d) < 300:
            continue
        f = features(d)
        liq = (f["value24"] >= 1e6).to_numpy()
        month = f.index.strftime("%Y-%m")
        member = np.array([s in mem.get(m, ()) for m in month])
        kinds = {
            "PUMP24": (f["r24"] >= 0.30) & (f["rvol24"] >= 3),
            "SPIKE1": (f["r1"] >= 0.10) & (f["rvol1"] >= 5),
            "DROP1": (f["r1"] <= -0.10) & (f["rvol1"] >= 5),
            "DROP4": (f["r4"] <= -0.15) & (f["rvol4"] >= 3),
            "START": (f["r1"] >= 0.05) & (f["rvol1"] >= 4) & (f["pre24"].abs() <= 0.08),
        }
        for k, m in kinds.items():
            ev = fresh(m) & liq & member
            for i in np.flatnonzero(ev):
                if i + 1 < len(f):   # the entry bar must exist before the cut
                    rows.append((s, f.index[i], k))
    E = pd.DataFrame(rows, columns=["sym", "t", "kind"])
    assert E["t"].max() < lib.CUT
    E["set"] = np.where(E["t"] < lib.TRAIN_END, "train", np.where(E["t"] >= lib.VAL_START, "val", "gap"))
    E.to_parquet(lib.OUT / "events.parquet")
    need: dict[str, set] = {}
    for s, t in zip(E["sym"], E["t"], strict=True):
        days = pd.date_range((t - pd.Timedelta("30h")).floor("D"), (t + pd.Timedelta("14h")).floor("D"), freq="D")
        need.setdefault(s, set()).update(f"{x:%Y-%m-%d}" for x in days if x < lib.CUT)
    (lib.OUT / "needed_days.json").write_text(json.dumps({k: sorted(v) for k, v in need.items()}))
    print(E.groupby(["kind", "set"]).size().unstack().to_string())
    print("coins with events", E["sym"].nunique(), "coin-days needed", sum(len(v) for v in need.values()))
    print("events per year", E.groupby([E["kind"], E["t"].dt.year]).size().unstack().to_string())


if __name__ == "__main__":
    main()
