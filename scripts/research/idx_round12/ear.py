"""IDX round 12, new family N2 (2026-12-10): drift after the earnings-announcement return, filing dates from idx.id.

PREREG.md part 4 fixes every setting. `fetch` reads www.idx.id GetFinancialReport (rdf; tw1, tw2, tw3, audit; report
years 2019-2026; plain GET, User-Agent "Edgewise", 1.2 s between calls) into filings.json: per company and period the
earliest File_Modified of the report and its attachments (a later re-upload cannot move the date earlier).
`design` runs the 9 cells on events with d1 from 2019-07-01 to 2023-12-31 and names the best passing cell (highest
demo account); `holdout` looks once at that cell on 2024-01-01 to 2026-11-27.

Event: d1 = the stock's first session dated after the filing's calendar date. EAR = close(d1+1) / close(d1-1) - 1
minus IHSG's return over the same two days. Signal at the close of d1+1 when EAR >= threshold and the 20-session
median value at d1-1 is Rp 1 bn or more; enter at the next open + 10 bps and the 0.15% fee; stop 3 ATR(14) of the
signal bar below the fill (checked from the fill bar on, a gap below fills at the open); otherwise out at the open
after `hold` sessions, - 10 bps and the 0.25% fee. One trade a stock at a time. A trade that cannot finish inside
the data is left out. Control: the events below the threshold with the same entry and exits.

  .venv/bin/python scripts/research/idx_round12/ear.py fetch | design | holdout
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import OUT

from edgewise.backtest import batch
from edgewise.data.market import load_ohlcv
from edgewise.screener.hunt import idx_tick
from edgewise.ta import indicators as ind

URL = ("https://www.idx.id/primary/ListedCompany/GetFinancialReport?indexFrom={i}&pageSize=100&year={y}&reportType=rdf"
       "&EmitenType=s&periode={p}&kodeEmiten=&SortColumn=KodeEmiten&SortOrder=asc")
GRID = [(th, h) for th in (0.03, 0.05, 0.08) for h in (20, 40, 60)]
DESIGN = ("2019-07-01", "2024-01-01")
HOLD = ("2024-01-01", "2026-11-28")
SLIP, BUYF, SELLF = 0.001, 0.0015, 0.0025


def _get(url: str) -> dict[str, Any]:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=60) as r:
        return json.loads(r.read())


def fetch() -> None:
    dest = OUT / "filings.json"
    got: dict[str, str] = json.loads(dest.read_text()) if dest.exists() else {}
    for y in range(2019, 2027):
        for p in ("tw1", "tw2", "tw3", "audit"):
            i, total = 1, None  # indexFrom is a 1-based page number (0 and 1 give the same page)
            while total is None or (i - 1) * 100 < total:
                try:
                    j = _get(URL.format(i=i, y=y, p=p))
                except Exception as e:  # noqa: BLE001 - a page that fails is retried once, then skipped and counted
                    time.sleep(5)
                    try:
                        j = _get(URL.format(i=i, y=y, p=p))
                    except Exception:  # noqa: BLE001
                        print(f"{y} {p} page {i}: {str(e)[:80]}")
                        break
                if not j.get("ResultCount") and i == 1 and total is None:  # an empty answer once came back for every year
                    time.sleep(15)
                    j = _get(URL.format(i=i, y=y, p=p))
                total = int(j.get("ResultCount") or 0)
                for r in j.get("Results") or []:
                    times = [r.get("File_Modified")] + [a.get("File_Modified") for a in r.get("Attachments") or []]
                    t = min(x for x in times if x)
                    key = f"{r['KodeEmiten']}|{y}|{p}"
                    got[key] = min(got.get(key, t), t)
                i += 1
                time.sleep(1.2)
            print(f"{y} {p}: {total} reports", flush=True)
    dest.write_text(json.dumps(got, indent=0))
    print(f"{len(got)} filings saved")


def events() -> pd.DataFrame:
    fil = json.loads((OUT / "filings.json").read_text())
    with open(OUT / "panel.pkl", "rb") as fh:
        panel = pickle.load(fh)
    ih = load_ohlcv("IDX:COMPOSITE", "1d", "2008-01-01", "2026-11-28")["close"]
    ih.index = pd.DatetimeIndex(ih.index).tz_convert("Asia/Jakarta").normalize().tz_localize(None)
    ih = ih[~ih.index.duplicated(keep="last")]
    rows = []
    by: dict[str, list[tuple[str, pd.Timestamp]]] = {}
    for k, t in fil.items():
        code, y, p = k.split("|")
        by.setdefault(code, []).append((f"{y} {p}", pd.Timestamp(t[:10])))
    for code, evs in by.items():
        pn = panel.get(f"IDX:{code}")
        if pn is None:
            continue
        day = pd.to_datetime(pn["day"].astype("datetime64[D]"))
        df = pd.DataFrame({k: pn[k].astype(float) for k in ("open", "high", "low", "close", "volume")}, index=day)
        df = df[~df.index.duplicated(keep="last")]
        c = df["close"].to_numpy()
        atr = ind.atr(df, 14).to_numpy()
        val = (df["close"] * df["volume"]).rolling(20, min_periods=20).median().to_numpy()
        ihc = ih.reindex(df.index, method="ffill").to_numpy()
        for what, fd in evs:
            d1 = int(df.index.searchsorted(fd, side="right"))
            if d1 < 21 or d1 + 2 >= len(df):
                continue
            ear = c[d1 + 1] / c[d1 - 1] - 1 - (ihc[d1 + 1] / ihc[d1 - 1] - 1)
            rows.append({"symbol": f"IDX:{code}", "what": what, "filed": fd, "d1": df.index[d1], "i": d1 + 1,
                         "ear": ear, "value": val[d1 - 1], "atr": atr[d1 + 1], "gap_days": (df.index[d1] - fd).days})
    ev = pd.DataFrame(rows).sort_values("d1").reset_index(drop=True)
    ev.attrs["panel"] = panel
    return ev


def simulate(ev: pd.DataFrame, panel: dict, hold: int, take: np.ndarray) -> pd.DataFrame:
    """Trades of the events where `take` is true (signal bar i = d1 + 1), engine rules (see the module docstring)."""
    out, busy = [], {}
    frames: dict[str, tuple] = {}
    for e, ok in zip(ev.itertuples(), take, strict=True):
        if not ok or not np.isfinite(e.atr) or e.atr <= 0:
            continue
        if e.symbol not in frames:
            pn = panel[e.symbol]
            frames[e.symbol] = (pd.to_datetime(pn["day"].astype("datetime64[D]")), pn["open"].astype(float),
                                pn["high"].astype(float), pn["low"].astype(float))
        day, o, _h, lo = frames[e.symbol]
        j = e.i + 1
        if j + hold >= len(o) or busy.get(e.symbol, -1) >= j:
            continue
        entry = o[j] * (1 + SLIP)
        stop = entry - 3 * e.atr
        k, ex, why = j, None, "time"
        while k < j + hold:
            if o[k] <= stop and k > j:
                ex, why = o[k], "stop_gap"
                break
            if lo[k] <= stop:
                ex, why = stop, "stop"
                break
            k += 1
        if ex is None:
            k = j + hold
            ex = o[k]
        busy[e.symbol] = k
        fill = ex * (1 - SLIP)
        pnl = fill - entry - entry * BUYF - fill * SELLF
        tick_pnl = (ex - idx_tick(ex)) - (o[j] + idx_tick(o[j])) - (o[j] + idx_tick(o[j])) * BUYF - (ex - idx_tick(ex)) * SELLF
        out.append({"symbol": e.symbol, "entry_time": int(pd.Timestamp(day[j], tz="Asia/Jakarta").timestamp()),
                    "exit_time": int(pd.Timestamp(day[k], tz="Asia/Jakarta").timestamp()), "entry": entry, "stop": stop,
                    "pct": 100 * pnl / entry, "r": pnl / (entry - stop), "r_tick": tick_pnl / (entry - stop),
                    "reason": why, "ear": e.ear, "bars": k - j + 1})
    return pd.DataFrame(out)


def figures(t: pd.DataFrame) -> dict[str, Any]:
    if t.empty:
        return {"n": 0}
    r = t["r"]
    w, lo = r[r > 0], r[r <= 0]
    d = batch.demo_account(t.to_dict("records"), batch.IDX_EQUITY, 100, "idx") or {}
    yrs = (t["entry_time"].max() - t["entry_time"].min()) / (365.25 * 86_400)
    return {"n": len(t), "per_year": round(len(t) / max(yrs, 1e-9), 1), "win": round(100 * len(w) / len(r), 1),
            "be_win": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1) if len(w) and len(lo) else None,
            "exp": round(float(r.mean()), 3), "exp_tick": round(float(t["r_tick"].mean()), 3),
            "pf": round(float(w.sum() / -lo.sum()), 2) if lo.sum() < 0 else None, "avg_pct": round(float(t["pct"].mean()), 2),
            "demo": d.get("return_pct"), "demo_dd": d.get("max_drawdown_pct")}


def run(window: tuple[str, str], cells: list[tuple[float, int]]) -> dict[str, Any]:
    ev = events()
    panel = ev.attrs["panel"]
    m = (ev["d1"] >= window[0]) & (ev["d1"] < window[1]) & (ev["value"] >= 1e9)
    sub = ev[m].reset_index(drop=True)
    res = {"events": int(m.sum()), "ear_quantiles": {str(q): round(float(sub["ear"].quantile(q)), 4) for q in (0.5, 0.8, 0.9, 0.95)},
           "median_gap_days": float(sub["gap_days"].median()), "cells": {}}
    for th, hold in cells:
        t = simulate(sub, panel, hold, (sub["ear"] >= th).to_numpy())
        c = simulate(sub, panel, hold, (sub["ear"] < th).to_numpy())
        f, fc = figures(t), figures(c)
        ok = bool(f["n"] >= 100 and f["exp"] >= 0.15 and (f["pf"] or 0) >= 1.3 and f["avg_pct"] > fc.get("avg_pct", 1e9))
        res["cells"][f"{th}/{hold}"] = {"trades": f, "control": fc, "pass": ok}
    return res


def main(cmd: str) -> None:
    if cmd == "fetch":
        fetch()
        return
    if cmd == "design":
        res = run(DESIGN, GRID)
        passing = {k: v for k, v in res["cells"].items() if v["pass"]}
        res["best"] = max(passing, key=lambda k: passing[k]["trades"]["demo"] or -1e9) if passing else None
        (OUT / "ear_design.json").write_text(json.dumps(res, indent=1, default=str))
    else:
        dest = OUT / "ear_holdout.json"
        if dest.exists():
            sys.exit("one look only")
        best = json.loads((OUT / "ear_design.json").read_text())["best"]
        if not best:
            sys.exit("no design cell passed: no holdout look (PREREG part 4)")
        th, hold = best.split("/")
        res = run(HOLD, [(float(th), int(hold))])
        f = res["cells"][best]["trades"]
        res["pass"] = bool(f["n"] >= 50 and f["exp"] >= 0.15 and (f["pf"] or 0) >= 1.3)
        dest.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, default=str)[:3500])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "design", "holdout"])
    main(ap.parse_args().cmd)
