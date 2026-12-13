"""Task 4, N3-N8: W2's daily families (round14/w2_crypto_bear sim.py + fam.py, unchanged) on the extended bars with the
chosen fast label in place of the shared bear label. Only paths and the label column are swapped.

View folder data/bvview/: pit_top100.json (+ 2026-12), spot_1d = shared cache + extension (merged copies),
funding = merged copies, perp_1h = links to the shared files (sim reads their first/last bar only).
Writes out/rules_daily.json and out/rules_daily_trades.parquet.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

import bc
import book

VIEW = bc.HERE / "data" / "bvview"


def make_view() -> None:
    if (VIEW / "done").exists():
        return
    for d in ("spot_1d", "funding", "funding_archive", "perp_1h"):
        (VIEW / d).mkdir(parents=True, exist_ok=True)
    mem = json.loads((bc.BV / "pit_top100.json").read_text())
    mem["2026-12"] = json.loads((bc.OUT / "pit_top100_2026-12.json").read_text())
    (VIEW / "pit_top100.json").write_text(json.dumps(mem))
    for s in sorted({s for v in mem.values() for s in v}):
        d = bc.load(s, "1d")
        if d is not None:
            d.to_parquet(VIEW / "spot_1d" / f"{s}.parquet")
    stems = {p.stem for d in ("funding", "funding_archive") for p in (bc.BV / d).glob("*.parquet")}
    stems |= {p.stem for p in (bc.EXT / "funding").glob("*.parquet")}
    for p in sorted(stems):
        f = bc.funding(p)
        if f is not None and len(f):
            f.to_parquet(VIEW / "funding" / f"{p}.parquet")
    for p in (bc.BV / "perp_1h").glob("*.parquet"):
        dst = VIEW / "perp_1h" / p.name
        if not dst.exists():
            os.symlink(p, dst)
    (VIEW / "done").write_text("ok")


def main() -> None:
    make_view()
    sys.path.insert(0, str(bc.W2))
    import common as C  # W2's
    import fam
    import sim
    C.BV = VIEW
    C.OUT = bc.OUT / "w2run"
    C.OUT.mkdir(exist_ok=True)
    sim.CACHE = C.OUT / "coins.pkl"
    fam.CFG = {k: fam.CFG[k] for k in ("F1a", "F1b", "F4c")}
    coins, R, _ = fam.prepare()
    F = json.loads((bc.OUT / "choice.json").read_text())["chosen"] or "L1"
    fast = book.LAB[F].astype(bool)
    shb = book.LAB["S"].astype(bool)
    eps = book.fast_episodes(fast)
    gates = {"fast": fast, "lag": fast & ~shb}
    vers = {"N3": ("F1.1", "fast"), "N4": ("F1.7", "fast"), "N5": ("F4.1", "fast"), "N6": ("F4.3", "fast"),
            "N7": ("F4.1", "lag"), "N8": ("F1.1", "lag")}
    out, trades = {}, []
    q10 = pd.Series(dtype=float)
    for gname, g in gates.items():
        SIG = {}
        for sym, v in coins.items():
            d = v["d"]
            gi = g.reindex(d.index).fillna(False).to_numpy(bool)
            d["lab"] = np.where(gi, "bear", "other")
            SIG[sym] = fam.masks(d, q10)
        for nv, (ver, gn) in vers.items():
            if gn != gname:
                continue
            t = fam.trades_of(coins, R, SIG, ver)
            if len(t):
                t["ep"] = ""
                for e, a, b in eps:
                    t.loc[(t["day"] >= a) & (t["day"] <= b), "ep"] = e
            pool = fam.pools(coins, R, fam.VCFG[ver])
            res = fam.judge(t, pool, ver)
            res["gate"] = gname
            res["last_day"] = str(t["day"].max().date()) if len(t) else None
            res["live_dec"] = {"n": int((t["day"] >= pd.Timestamp("2026-11-13", tz="UTC")).sum()) if len(t) else 0,
                               "mean": round(float(t.loc[t["day"] >= pd.Timestamp("2026-11-13", tz="UTC"), "r"].mean()), 3)
                               if len(t) and (t["day"] >= pd.Timestamp("2026-11-13", tz="UTC")).any() else None}
            out[nv] = res
            if len(t):
                trades.append(t.assign(version=nv))
            print(nv, ver, gname, "design", {k: res["design"].get(k) for k in ("n", "days", "mean", "mean2", "pf", "b5")},
                  "val", {k: res["validation"].get(k) for k in ("n", "days", "mean", "mean2", "pf", "b5", "ex3c10d")},
                  "pass", res.get("design_pass"), res.get("val_pass"), flush=True)
    (bc.OUT / "rules_daily.json").write_text(json.dumps({"label": F, "results": out}, indent=1, default=str))
    if trades:
        pd.concat(trades, ignore_index=True).to_parquet(bc.OUT / "rules_daily_trades.parquet")


if __name__ == "__main__":
    main()
