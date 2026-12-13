"""Task 2a: the eight candidate labels and the shared one on BTC daily, turning points, lag (PREREG "Turning points").

Writes out/labels.csv (day, close, shared, L1..L8), out/lag.json, out/lag.md.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import bc

NAMES = {"S": "shared (SMA50/200)", "L1": "sma50x", "L2": "dd90", "L3": "ret30", "L4": "don55", "L5": "volbear",
         "L6": "c200", "L7": "slope50", "L8": "breadth"}


def breadth50() -> pd.Series:
    """Share of the month's PIT top 40 (>= 50 bars) with close > own SMA50, per day."""
    mem = json.loads((bc.BV / "pit_top40.json").read_text())
    mem["2026-12"] = json.loads((bc.OUT / "pit_top40_2026-12.json").read_text())
    coins = sorted({s for v in mem.values() for s in v})
    above, valid = {}, {}
    for s in coins:
        d = bc.load(s, "1d")
        if d is None or d.empty:
            continue
        c = d["close"].astype(float)
        c.index = pd.DatetimeIndex(c.index).normalize()
        c = c[~c.index.duplicated()]
        s50 = c.rolling(50).mean()
        above[s] = (c > s50).astype(float).where(s50.notna())
    A = pd.DataFrame(above).sort_index()
    A = A[A.index <= bc.LAST_DAY]
    months = A.index.strftime("%Y-%m")
    M = pd.DataFrame(False, index=A.index, columns=A.columns)
    for m in np.unique(months):
        cols = [s for s in mem.get(m, []) if s in M.columns]
        M.loc[months == m, cols] = True
    X = A.where(M)
    n = X.notna().sum(1)
    return (X.sum(1) / n).where(n >= 20)


def zigzag(c: pd.Series, th: float = 0.30) -> list[tuple[pd.Timestamp, str]]:
    """Confirmed turning points of closes ('top' | 'bottom'), th reversal. The series start and the last, unconfirmed
    extreme are left out."""
    v = c.to_numpy()
    pts, mode, hi_i, lo_i = [], None, 0, 0
    for i in range(1, len(v)):
        if mode != "down" and v[i] > v[hi_i]:
            hi_i = i
        if mode != "up" and v[i] < v[lo_i]:
            lo_i = i
        if mode != "down" and v[i] <= v[hi_i] * (1 - th):
            pts.append((hi_i, "top"))
            mode, lo_i = "down", i
        elif mode != "up" and v[i] >= v[lo_i] * (1 + th):
            pts.append((lo_i, "bottom"))
            mode, hi_i = "up", i
    return [(c.index[i], k) for i, k in pts if i > 0]


def lags(bear: pd.Series, pts: list, end: pd.Timestamp) -> list[dict]:
    out = []
    for k, (t, kind) in enumerate(pts):
        nxt = pts[k + 1][0] if k + 1 < len(pts) else end
        w = bear[(bear.index >= t) & (bear.index <= nxt)]
        if kind == "top":
            hit = w[w == 1]
            lag, miss = ((hit.index[0] - t).days, False) if len(hit) else ((nxt - t).days, True)
        else:
            if w.iloc[0] != 1:
                lag, miss = 0, False
            else:
                off = w[w != 1]
                lag, miss = ((off.index[0] - t).days, False) if len(off) else ((nxt - t).days, True)
        out.append({"date": str(t.date()), "kind": kind, "lag": int(lag), "miss": miss})
    return out


def entries(bear: pd.Series, c: pd.Series) -> list[dict]:
    """Each bear run: BTC return in the 60 days before entry and while bear."""
    b = bear.to_numpy()
    out, i = [], 0
    while i < len(b):
        if b[i] == 1 and (i == 0 or b[i - 1] != 1):
            j = i
            while j + 1 < len(b) and b[j + 1] == 1:
                j += 1
            pre = c.iloc[i] / c.iloc[max(0, i - 60)] - 1
            dur = c.iloc[min(j + 1, len(c) - 1)] / c.iloc[i] - 1
            out.append({"start": str(c.index[i].date()), "end": str(c.index[j].date()), "days": j - i + 1,
                        "pre60": round(float(pre) * 100, 1), "during": round(float(dur) * 100, 1)})
            i = j + 1
        else:
            i += 1
    return out


def main() -> None:
    c = bc.btc_close()
    L = bc.labels(c, breadth50())
    L.insert(0, "S", (bc.shared(c) == "bear").astype(int))
    L.insert(0, "shared", bc.shared(c))
    L.insert(0, "close", c)
    L.index.name = "day"
    L.to_csv(bc.OUT / "labels.csv")
    pts = zigzag(c)
    res = {"turning_points": [(str(t.date()), k) for t, k in pts]}
    rows = []
    for k in NAMES:
        lg = lags(L[k], pts, c.index[-1])
        des = [x for x in lg if pd.Timestamp(x["date"], tz="UTC") < bc.CUT]
        val = [x for x in lg if pd.Timestamp(x["date"], tz="UTC") >= bc.CUT]
        en = entries(L[k], c)
        des_d = L.loc[L.index < bc.CUT, k]
        val_d = L.loc[L.index >= bc.CUT, k]
        rows.append({"label": k, "name": NAMES[k],
                     "design_mean_lag": round(float(np.mean([x["lag"] for x in des])), 1),
                     "design_top_lag": [x["lag"] for x in des if x["kind"] == "top"],
                     "design_bottom_lag": [x["lag"] for x in des if x["kind"] == "bottom"],
                     "design_misses": sum(x["miss"] for x in des),
                     "val_mean_lag": round(float(np.mean([x["lag"] for x in val])), 1) if val else None,
                     "val_top_lag": [x["lag"] for x in val if x["kind"] == "top"],
                     "val_bottom_lag": [x["lag"] for x in val if x["kind"] == "bottom"],
                     "bear_share_design": round(float(des_d.mean()) * 100, 1), "bear_share_val": round(float(val_d.mean()) * 100, 1),
                     "runs_design": sum(pd.Timestamp(e["start"], tz="UTC") < bc.CUT for e in en),
                     "runs_val": sum(pd.Timestamp(e["start"], tz="UTC") >= bc.CUT for e in en),
                     "runs_ge20d_val": [e for e in en if pd.Timestamp(e["start"], tz="UTC") >= bc.CUT and e["days"] >= 20],
                     "median_pre60": float(np.median([e["pre60"] for e in en if e["days"] >= 5])) if en else None,
                     "share_runs_btc_rose": round(float(np.mean([e["during"] > 0 for e in en if e["days"] >= 5])) * 100, 1) if en else None,
                     "state_on_last_day": int(L[k].iloc[-1]), "first_day_of_current_state": str(
                         L.index[(L[k] != L[k].iloc[-1]).to_numpy().nonzero()[0][-1] + 1].date())})
    res["labels"] = rows
    (bc.OUT / "lag.json").write_text(json.dumps(res, indent=1, default=str))
    md = ["| label | design mean lag (d) | tops | bottoms | misses | bear % design | bear % val | val tops | val bottoms | runs d/v | median BTC 60d before entry % | runs where BTC rose % | now | since |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['label']} {r['name']} | {r['design_mean_lag']} | {r['design_top_lag']} | {r['design_bottom_lag']} | "
                  f"{r['design_misses']} | {r['bear_share_design']} | {r['bear_share_val']} | {r['val_top_lag']} | {r['val_bottom_lag']} | "
                  f"{r['runs_design']}/{r['runs_val']} | {r['median_pre60']} | {r['share_runs_btc_rose']} | "
                  f"{'bear' if r['state_on_last_day'] else 'not'} | {r['first_day_of_current_state']} |")
    (bc.OUT / "lag.md").write_text("Turning points (30% zigzag): " + ", ".join(f"{d} {k}" for d, k in res["turning_points"]) + "\n\n" + "\n".join(md) + "\n")
    print("\n".join(md[2:]))


if __name__ == "__main__":
    main()
