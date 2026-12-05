"""Crypto round 4, part B (B1, B2, B4): strategy files on every point-in-time perp coin, dead ones included. Design only.

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md. Signals, trades, figures and grades
come from crypto_round3 and crypto_round2. The differences are no coin limit, 3 workers (8 GB Mac), the share of trades
stopped out at a full loss, the break-even win rate, and each trade's R again with the funding actually paid or received.

  .venv/bin/python scripts/research/crypto_round4_rules.py FILE.yaml [...] [--plans base half ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round3 as r3
import crypto_round4 as r4

from edgewise.backtest import engine
from edgewise.strategies.spec import load_spec, trade_kind

OUT = r3.OUT.parent / "crypto_round4"


def actual_funding(t: pd.DataFrame) -> pd.Series:
    """Each trade's R with the settlements between its entry and exit instead of the engine's flat rate. Uses the entry
    size throughout, so it is approximate for trades with partial exits. NaN where the archive has no rate."""
    out = pd.Series(np.nan, index=t.index)
    risk = (t["pnl"] / t["r"]).where(t["r"].abs() > 1e-9)
    for sym, g in t.groupby("symbol"):
        s = r4.funding(sym)
        if s is None:
            continue
        s = s[~s.index.duplicated()]
        cum = s.cumsum()
        a, b = pd.DatetimeIndex(g["entry_time"]), pd.DatetimeIndex(g["exit_time"])
        have = (a >= s.index[0]) & (b <= s.index[-1] + pd.Timedelta("24h"))
        paid = cum.reindex(b, method="ffill").to_numpy() - cum.reindex(a, method="ffill").fillna(0.0).to_numpy()
        d = np.where(g["side"] == "long", 1.0, -1.0)
        real = d * paid * (g["entry"] * g["qty"]).abs().to_numpy()
        new = g["r"].to_numpy() + (g["funding"].to_numpy() - real) / risk.loc[g.index].to_numpy()
        out.loc[g.index] = np.where(have, new, np.nan)
    return out


def extra(x: pd.DataFrame) -> dict[str, Any]:
    r = x["r"].to_numpy(float)
    w, los = r[r > 0], r[r <= 0]
    day = x.groupby(pd.DatetimeIndex(x["entry_time"]).floor("D"))["r"].agg(["sum", "count"])
    se = float(np.sqrt(((day["sum"] - r.mean() * day["count"]) ** 2).sum())) / len(r)
    act = actual_funding(x).dropna()
    by_year = x.groupby(pd.DatetimeIndex(x["entry_time"]).year)["r"].agg(["mean", "count"])
    return {"breakeven_win": round(100 * -los.mean() / (w.mean() - los.mean()), 1) if len(w) and len(los) else None,
            "full_stops": round(100 * float((r <= -0.95).mean()), 1),
            "t_by_day": round(float(r.mean()) / se, 2) if se > 0 else None,
            "real_funding_r": round(float(act.mean()), 3) if len(act) else None,
            "real_funding_share": round(len(act) / len(x), 2),
            "by_year": {int(y): [round(float(v["mean"]), 3), int(v["count"])] for y, v in by_year.iterrows()}}


def trades(path: str, mode: str, plans: list[str]) -> pd.DataFrame:
    months = r4.coins(f"{r3.HOLD:%Y-%m}")
    with ProcessPoolExecutor(3) as ex:
        jobs = [(path, c, months[c], False, mode, plans) for c in sorted(months)]
        parts = [p for p in ex.map(r3.run_coin, jobs, chunksize=2) if not p.empty]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="+")
    ap.add_argument("--plans", nargs="+", default=list(r3.EVERY), choices=list(r3.EVERY))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    span = (r3.HOLD - r3.START).days / 365.25
    for path in a.specs:
        spec, t0 = load_spec(path), time.time()
        mode = "intraday" if trade_kind(spec.raw, str(spec.timeframe)) == "intraday" else "swing"
        t = trades(path, mode, a.plans)
        print(f"{Path(path).stem} [{mode} {spec.timeframe}] design, all coins, {time.time() - t0:.0f}s", flush=True)
        if t.empty:
            print("  no trades")
            continue
        assert pd.DatetimeIndex(t["exit_time"]).max() < r3.HOLD  # a design run never reads a holdout price
        res = {}
        for plan in a.plans:
            x = t[t["plan"] == plan]
            if x.empty:
                print(f"  {plan:8s} no trades")
                continue
            res[plan] = r3.line(plan, x, x, mode, span) | extra(x[~x["x2"]])
            print("           " + " ".join(f"{k} {res[plan][k]}" for k in
                  ("breakeven_win", "full_stops", "t_by_day", "real_funding_r", "real_funding_share", "by_year")), flush=True)
        digest = hashlib.sha1(Path(path).read_text().encode()).hexdigest()[:12]
        with (OUT / "runs.jsonl").open("a") as f:
            f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), "spec": path, "digest": digest,
                                "engine_slip": engine.Costs.from_spec(spec).__dict__, "res": res}, default=str) + "\n")


if __name__ == "__main__":
    main()
