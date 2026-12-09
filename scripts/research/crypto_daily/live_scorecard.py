"""What the crypto brief has forecast since it went live, scored. Reads data/crypto-forecasts.csv and the saved daily
briefs; writes nothing to either. Nothing was tuned on these hours (the hourly model was fitted on data to 2026-11-01).

By side and horizon: forecasts scored, hit rate, direction calls (chance 55% or more either way) and how many were right,
the same hours under three simple rules, and how often the 80% band held. Horizons overlap (the 4-hour forecast made at
10:00 and the one made at 11:00 share three hours) and the hours of one day move together, so the honest sample is
closer to the number of days. The last candle's sign comes from candles fetched by daily_data.py, and the logged
outcomes are checked against the same candles.

  .venv/bin/python scripts/research/crypto_daily/live_scorecard.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import daily_data as data

from edgewise.brief import crypto as brief
from edgewise.brief import crypto_daily as daily
from edgewise.brief import crypto_hourly as hourly

OUT = data.perp.CACHE.parents[1] / "results" / "research" / "crypto_daily"


def main() -> None:
    log = pd.read_csv(hourly.LOG)
    t = pd.to_datetime(log["as_of"], unit="s", utc=True)
    b = data.btc_1h()
    alts = hourly.basket(data.alt_closes(), data.lists())
    ret = {"btc": np.log(b["close"]).diff(), "alts": np.log1p(alts["ret"])}
    log["last"] = [ret[s].get(when - hourly.H, np.nan) for s, when in zip(log["side"], t, strict=True)]  # the candle that closed at as_of
    again = np.array([ret[s].reindex(pd.date_range(when, periods=h, freq="h")).sum(min_count=h)
                      for s, when, h in zip(log["side"], t, log["h"], strict=True)])
    both = log["y"].notna() & np.isfinite(again)
    print(f"log: {len(log)} rows, {t.nunique()} hours on {t.dt.floor('D').nunique()} UTC days, {t.min():%Y-%m-%d %H:%M} to {t.max():%Y-%m-%d %H:%M}; "
          f"duplicates {int(log.duplicated(['as_of', 'side', 'h']).sum())}, in time order {bool(log['as_of'].is_monotonic_increasing)}")
    for side in ("btc", "alts"):
        m = both & (log["side"] == side)
        print(f"  logged outcome against candles fetched again, {side}: {int(m.sum())} rows, largest difference {np.abs(log.loc[m, 'y'] - again[m]).max():.2e}")
    done = log[log["y"].notna() & (log["y"] != 0) & log["last"].notna()].assign(t=t)
    print(f"scored {int(log['y'].notna().sum())}, unchanged closes left out {int((log['y'] == 0).sum())}, without the candle before {int(log['last'].isna().sum())}")
    rows = []
    for (side, h), g in done.groupby(["side", "h"], sort=False):
        up, call = g["y"] > 0, (g["p_up"] >= hourly.UP_AT) | (g["p_up"] <= hourly.DOWN_AT)
        hit = (g["p_up"] > 0.5) == up
        rows.append({"side": side, "h": int(h), "n": len(g), "apart": int((g["t"].dt.hour % h == 0).sum()), "days": int(g["t"].dt.floor("D").nunique()),
                     "hit": hit.mean() * 100, "calls": int(call.sum()), "calls_right": int(hit[call].sum()),
                     "always_up": up.mean() * 100, "repeat": ((g["last"] > 0) == up).mean() * 100, "reverse": ((g["last"] <= 0) == up).mean() * 100,
                     "band": ((g["y"] >= g["lo"]) & (g["y"] <= g["hi"])).mean() * 100})
    print(pd.DataFrame(rows).round(1).to_string(index=False))

    # the daily verdict: each saved daily record against the candle that opened as it was made
    d = daily.day_bars(b)
    move = {"btc": np.log(d["close"]).diff(), "alts": daily._intraday(ret["alts"])["ret"]}
    verdicts = []
    saved = brief.keys()  # the saved briefs, not a dict's keys
    for k in saved:
        rec = brief.load(k["key"])
        if rec is None or rec.get("live"):
            continue
        day = pd.Timestamp(rec["key"], tz="UTC")
        for side in ("btc", "alts"):
            verdicts.append({"day": rec["key"], "side": side, "verdict": rec[side]["verdict"], "next": move[side].get(day, np.nan)})
    v = pd.DataFrame(verdicts).dropna(subset=["next"]).sort_values(["side", "day"])
    v["right"] = np.where(v["verdict"] == "bull", v["next"] > 0, np.where(v["verdict"] == "bear", v["next"] < 0, np.nan))
    print(f"\ndaily verdict records {v['day'].min()} to {v['day'].max()}, scored on the next UTC candle:")
    summary = v.groupby(["side", "verdict"], dropna=False).agg(days=("next", "size"), up=("next", lambda x: int((x > 0).sum())),
                                                                right=("right", "sum"), mean_pct=("next", lambda x: x.mean() * 100))
    print(summary.round(2).to_string())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "live_scorecard.json").write_text(json.dumps({"hourly": rows, "verdict": v.to_dict("records")}, default=float, indent=1))


if __name__ == "__main__":
    main()
