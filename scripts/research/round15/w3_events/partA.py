"""Part A: entry timing of the frozen Delisting Notice Short (PREREG.md, Part A). Exits frozen: stop at entry open +
2 x ATR24, no target, time exit 72 h after entry. Costs 0.05% + 30 bps a side, real funding; 2x run.
  .venv/bin/python -I scripts/research/round15/w3_events/partA.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402

H = pd.Timedelta(hours=1)
LAT = (1, 2, 5, 15, 30, 60)
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


class HourBars(lib.Bars):
    """The same bars resampled to 1h, for the research semantics (stop checked on hourly bars)."""

    def __init__(self, b: lib.Bars):
        h = b.hourly()
        self.sym, self.df, self.fund = b.sym, h, b.fund
        self.t = (h.index.as_unit("ns").asi8 // lib.NS_MIN).astype(np.int64)
        self.o, self.h, self.l, self.c = (h[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.qv = h["quote_volume"].to_numpy(float)


def one(b: lib.Bars, i0: int, atr: float, k: float) -> dict | None:
    o0 = b.o[i0]
    e = o0 * (1 - lib.SLIP * k)                    # short fill: walk() applies (1 + side*slip) = (1 - slip)
    S_eff = (o0 + 2 * atr) / e - 1                 # stop PRICE = entry open + 2 ATR, as the frozen rule
    r = lib.walk(b, i0, int(b.t[i0]) + 72 * 60, -1, S_eff, None, k=k)
    if r is None:
        return None
    r["R"] = r["net"] / (2 * atr / o0)             # round 10's R: net / (2 ATR / entry open)
    r["S"] = 2 * atr / o0
    return r


def main():
    ev = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    ev = ev[ev.fam == "A"].reset_index(drop=True)
    reg = lib.regimes()
    rows, skipped = [], []
    for _, e in ev.iterrows():
        b = lib.Bars(e.perp, e.t - 27 * H, e.t + 76 * H)
        if len(b.t) == 0:
            skipped.append((e.perp, str(e.t), "no 1m bars")); continue
        hb = HourBars(b)
        pre = hb.df[(hb.df.index > e.t - 25 * H) & (hb.df.index <= e.t - H)]
        atr = lib.atr24(b, e.t)
        if pre.empty or atr is None or atr <= 0:
            skipped.append((e.perp, str(e.t), "no traded hour in the 24 h before / no ATR")); continue
        ent_h = (e.t + pd.Timedelta(minutes=5)).ceil("h")
        m_h = lib.to_min(ent_h)
        ih = int(np.searchsorted(hb.t, m_h))
        if ih >= len(hb.t) or hb.t[ih] != m_h:
            skipped.append((e.perp, str(e.t), "research entry hour did not trade")); continue
        lab, fb = lib.label_at(reg, e.t)
        base = dict(sym=e.perp, t=e.t, day=e.t.floor("D"), split=e.split, year=e.t.year, regime=lab, fast_bear=fb)
        m_sig = lib.to_min(e.t.floor("min"))
        for k in (1.0, 2.0):
            cells = {}
            cells["A-H"] = one(hb, ih, atr, k)
            i_r = b.first_traded(m_h)
            cells["A-R"] = one(b, i_r, atr, k) if i_r is not None else None
            for L in LAT:
                i = b.first_traded(m_sig + 1 + L)
                cells[f"A-L{L}"] = one(b, i, atr, k) if i is not None else None
            ph = []
            for p in range(0, 60, 5):
                i = b.first_traded(m_h + p + 5)
                if i is not None:
                    ph.append(one(b, i, atr, k))
            ph = [x for x in ph if x]
            if len(ph) == 12:
                cells["A-B"] = {**ph[0], **{c: float(np.mean([x[c] for x in ph])) for c in ("R", "net", "gross", "fund")},
                                "why": "mean of 12 phases"}
            for c, r in cells.items():
                if r:
                    rows.append({**base, "cell": c, "k": k, **{x: r[x] for x in ("entry_time", "exit_time", "entry", "S",
                                 "why", "gross", "fees", "fund", "fund_real", "net", "R")}})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "partA_trades.csv", index=False)
    pd.DataFrame(skipped, columns=["perp", "t", "why"]).to_csv(OUT / "partA_skipped.csv", index=False)
    # keep events that have every cell, so the curve compares the same events
    full = T[T.k == 1].groupby(["sym", "t"]).cell.nunique()
    keep = full[full == full.max()].index
    T = T.set_index(["sym", "t"]).loc[lambda d: d.index.isin(keep)].reset_index()
    T["entry_time"] = T["day"]                         # cluster on the notice's UTC day
    res = {"events": int(len(keep)), "skipped": len(skipped), "cells": {}}
    for (c, k), g in T.groupby(["cell", "k"]):
        d = {}
        for sp in ("design", "validation"):
            d[sp] = lib.stats(g[g.split == sp])
        d["by_year"] = {int(y): lib.stats(x)["mean"] for y, x in g.groupby("year")}
        d["by_year_n"] = {int(y): len(x) for y, x in g.groupby("year")}
        d["by_regime_val"] = {r: [len(x), lib.stats(x)["mean"]] for r, x in g[g.split == "validation"].groupby("regime")}
        d["fast_bear_val"] = {str(r): [len(x), lib.stats(x)["mean"]] for r, x in g[g.split == "validation"].groupby("fast_bear")}
        d["stops"] = int(g.why.str.contains("stop").sum())
        res["cells"][f"{c}|{k:g}x"] = d
    # paired differences (day-clustered bootstrap of the mean paired difference)
    pv = T.pivot_table(index=["sym", "t", "day", "split"], columns=["cell", "k"], values="R").reset_index()
    pairs = {}
    for a, bb in [("A-L1", "A-B"), ("A-L2", "A-B"), ("A-L1", "A-H"), ("A-R", "A-H"), ("A-B", "A-H")]:
        for k in (1.0, 2.0):
            for sp in ("design", "validation"):
                x = pv[pv.split.eq(sp)]
                dd = pd.DataFrame({"entry_time": x.day, "R": x[(a, k)] - x[(bb, k)]}).dropna()
                if len(dd):
                    bs = lib.boot(dd)
                    pairs[f"{a}-{bb}|{k:g}x|{sp}"] = [len(dd), round(float(dd.R.mean()), 3), round(float(np.percentile(bs, 5)), 3)]
    res["paired"] = pairs
    (OUT / "partA_result.json").write_text(json.dumps(res, indent=1, default=str))
    order = ["A-H", "A-R", "A-B"] + [f"A-L{L}" for L in LAT]
    for k in ("1x", "2x"):
        print(k, "events", res["events"])
        for c in order:
            d = res["cells"].get(f"{c}|{k}")
            if d:
                print(f" {c:6s} D n{d['design'].get('n')} {d['design'].get('mean')} | V n{d['validation'].get('n')} "
                      f"{d['validation'].get('mean')} pf{d['validation'].get('pf')} b5 {d['validation'].get('boot5')}")
    for k_, v in pairs.items():
        print(" pair", k_, v)


if __name__ == "__main__":
    main()
