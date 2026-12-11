"""IDX round 12, part 3 (2026-12-10): managed exits on every IDX daily strategy, beside the plain version.

PREREG.md part 3. Reads data/results/research/idx_round12/trades.parquet (collect.py ran every version on 2009-2026 in
one pass). `design` prints entries from 2018-01-01 only and writes the kept versions (round 6 selection rule) to
exits_kept.json; `holdout` then reads ONLY those versions on entries 2009-2017 (2015-2017 apart), once.

  .venv/bin/python scripts/research/idx_round12/exits.py design
  .venv/bin/python scripts/research/idx_round12/exits.py holdout
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import idx_round6_harness as h6
from collect import OUT, STRATS, VARIANTS

SPLIT = h6.SPLIT
EARLY = int(pd.Timestamp("2015-01-01", tz="Asia/Jakarta").timestamp())
NAMES = {"X0": "plain", "X1": "1/3 off at +1R, BE at +1R", "X2": "1/2 off at +2R, BE at +1R",
         "X3": "SL+ ladder 2>1, 3>2, 5>3.5R", "X4": "early TP: RSI>80 at +2R", "X5": "soft time stop 20",
         "X6": "15% take-profit"}


def _load() -> pd.DataFrame:
    return pd.read_parquet(OUT / "trades.parquet", columns=["strategy", "x", "symbol", "entry_time", "exit_time", "entry",
                                                             "stop", "pct", "r", "bars", "reason"])


def _fig(t: pd.DataFrame, label: str) -> dict[str, Any]:
    f = h6.figures(t.to_dict("records"), label)
    if f.get("trades"):
        yrs = (t["entry_time"].max() - t["entry_time"].min()) / (365.25 * 86_400)
        f["per_year"] = round(len(t) / max(yrs, 1e-9), 1)
        r = t["r"]
        w, lo = r[r > 0], r[r <= 0]
        f["be_win"] = round(100 * -lo.mean() / (w.mean() - lo.mean()), 1) if len(w) and len(lo) else None
    return f


def line(f: dict[str, Any]) -> str:
    if not f.get("trades"):
        return f"| {f['label']} | 0 |"
    return (f"| {f['label']} | {f['trades']} | {f['per_year']} | {f['win']} | {f['be_win']} | {f['exp_r']:+.3f} | "
            f"{f['pf']} | {f['demo']} | {f['demo_dd']} | {f['hit10']} | {f['p05']:+.3f} | {f['no_top']:+.3f} |")


HEAD = ("| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | "
        "Stock-resampled p05 R | Without top 5% stocks R |\n|---|---|---|---|---|---|---|---|---|---|---|---|")


def keep(p: dict[str, Any], v: dict[str, Any]) -> tuple[bool, str]:
    """Round 6 selection rule (PREREG part 3)."""
    why = []
    if not v.get("trades"):
        return False, "no trades"
    if (v["demo"] or -1e9) < (p["demo"] or -1e9):
        why.append("demo below parent")
    if v["exp_r"] < p["exp_r"] - 0.05:
        why.append("expectancy below parent - 0.05R")
    if v["per_year"] < 0.6 * p["per_year"] or v["trades"] < 100:
        why.append("too few trades")
    if p["p05"] > 0 and p["no_top"] > 0 and not (v["p05"] > 0 and v["no_top"] > 0):
        why.append("fails the clustered tests the parent passes")
    return not why, "; ".join(why) or "kept"


def design() -> None:
    t = _load()
    d = t[t["entry_time"] >= SPLIT]
    kept, out = {}, []
    for s in STRATS:
        out.append(f"\n#### {s}\n{HEAD}")
        p = _fig(d[(d["strategy"] == s) & (d["x"] == "X0")], "X0 plain")
        out.append(line(p))
        for x in VARIANTS:
            v = _fig(d[(d["strategy"] == s) & (d["x"] == x)], f"{x} {NAMES[x]}")
            ok, why = keep(p, v)
            out.append(line(v) + f" {why} |")
            if ok:
                kept.setdefault(s, []).append(x)
    text = "\n".join(out)
    (OUT / "exits_design.md").write_text(text + "\n")
    (OUT / "exits_kept.json").write_text(json.dumps(kept, indent=1))
    print(text)
    print("kept:", kept)


def holdout() -> None:
    dest = OUT / "exits_holdout.md"
    if dest.exists():
        sys.exit(f"{dest} exists: one look per kept version")
    kept = json.loads((OUT / "exits_kept.json").read_text())
    t = _load()
    h = t[t["entry_time"] < SPLIT]
    out = []
    for s, xs in kept.items():
        out.append(f"\n#### {s} (holdout, entries 2009-2017)\n{HEAD}")
        p = _fig(h[(h["strategy"] == s) & (h["x"] == "X0")], "X0 plain")
        out.append(line(p))
        for x in xs:
            v = _fig(h[(h["strategy"] == s) & (h["x"] == x)], f"{x} {NAMES[x]}")
            ok = bool(v.get("trades") and (v["demo"] or -1e9) >= (p["demo"] or -1e9) and v["exp_r"] >= p["exp_r"] - 0.05)
            out.append(line(v) + f" {'replaces the parent' if ok else 'does not replace'} |")
            for lab, m in (("2015-2017", lambda q: q["entry_time"] >= EARLY), ("2009-2014", lambda q: q["entry_time"] < EARLY)):
                for xx in ("X0", x):
                    q = h[(h["strategy"] == s) & (h["x"] == xx)]
                    out.append(line(_fig(q[m(q)], f"  {lab} {xx}")))
    text = "\n".join(out)
    dest.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["design", "holdout"])
    a = ap.parse_args()
    design() if a.cmd == "design" else holdout()
