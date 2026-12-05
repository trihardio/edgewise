"""How much does survivorship flatter the IDX averaging-down study? (2026-12-04)

`idx_avgdown_study.py` used today's Yahoo list, so no stock that was delisted or went silent is in it. The exchange's own
daily summaries (`brief.data.official_panel`, 2021-11-23 onward) list every stock that traded THAT day, so stocks that
later stopped trading are in them. This runs the study's headline event on that panel twice: every stock, and only the
stocks on today's Yahoo list. The gap between the two is the survivorship bias over 2021-2026.

Event (as in the study): close <= 0.70 x the highest close of the prior 60 sessions, first session under it, 20-session
mean traded value >= Rp 5bn, close >= Rp 50, re-armed 60 sessions later. The holder owns 1 unit bought at that high.
BLIND add: 0.5 x the high in cash at the next close with volume. Horizon N sessions on the exchange's calendar. Costs
0.3% a side. Prices: the exchange's closes adjusted for splits and rights (not dividends).
A stock whose last trade comes before the horizon ends is valued two ways: at its last close (lower bound on the harm)
and at zero (an IDX forced delisting usually leaves holders unable to sell; upper bound).
Run:  PYTHONPATH=src .venv/bin/python scripts/research/idx_avgdown_survivorship.py
Writes data/results/avgdown_survivorship.txt and .json.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from edgewise.brief import data

D, LOOK, REARM, C, LIQ, MINPX = 0.30, 60, 60, 0.003, 5e9, 50
OUT = Path(__file__).resolve().parents[2] / "data" / "results"


def main() -> None:
    p = data.official_panel()
    close, vol, val = p["close"], p["raw_volume"].fillna(0), p["value"].fillna(0)
    cal = close.index
    end = cal[-1]
    alive_today = {u["ticker"] for u in data.universe()}
    last_trade = (vol > 0).apply(lambda s: s[s].index.max() if s.any() else pd.NaT)
    stopped = set(last_trade[last_trade < end - pd.Timedelta(days=30)].index)
    rows, lines = [], []
    for t in close.columns:
        c = close[t].ffill().to_numpy(float)
        v, liq = vol[t].to_numpy(float), val[t].rolling(20).mean().to_numpy(float)
        hi = pd.Series(c).shift(1).rolling(LOOK).max().to_numpy()
        stop_i = cal.get_loc(last_trade[t]) if pd.notna(last_trade[t]) else -1
        armed = -10**9
        for i in range(LOOK + 1, len(c)):
            thr = (1 - D) * hi[i]
            if not (c[i] <= thr < c[i - 1]) or not (liq[i] >= LIQ and c[i] >= MINPX) or i - armed < REARM:
                continue
            armed = i
            j = next((k for k in range(i + 1, len(c)) if v[k] > 0), None)
            if j is None:
                continue
            for n in (60, 120):
                h = i + n
                if h >= len(c):
                    continue
                dies = t in stopped and stop_i < h
                for bound in ("last", "zero"):
                    px = 0.0 if dies and bound == "zero" else c[min(h, stop_i) if dies else h]
                    rows.append({"t": t, "date": cal[i], "n": n, "bound": bound, "dies": dies, "today": t in alive_today,
                                 "tranche": px * (1 - C) / (c[j] * (1 + C)) - 1,
                                 "hold": px * (1 - C) / (hi[i] * (1 + C)) - 1,
                                 "with_add": (px * (1 - C) * (1 + 0.5 * hi[i] / (c[j] * (1 + C))) - 1.5 * hi[i] * (1 + C)) / (hi[i] * (1 + C))})
    e = pd.DataFrame(rows)
    res = {}
    lines.append(f"Panel {cal[0].date()}..{end.date()}, {close.shape[1]} stocks, {len(stopped)} stopped trading 30+ days before the end, "
                 f"{len(set(close.columns) - alive_today)} not on today's Yahoo list.")
    for n in (60, 120):
        for bound in ("last", "zero"):
            g = e[(e.n == n) & (e.bound == bound)]
            for name, sub in (("all stocks", g), ("today's list only", g[g.today])):
                r = {"events": len(sub), "dies": int(sub.dies.sum()), "tranche_mean": 100 * sub.tranche.mean(),
                     "tranche_median": 100 * sub.tranche.median(), "hold_mean": 100 * sub.hold.mean(),
                     "with_add_mean": 100 * sub.with_add.mean(), "first": str(sub.date.min().date()) if len(sub) else None,
                     "last": str(sub.date.max().date()) if len(sub) else None}
                res[f"N{n} {bound} {name}"] = r
                lines.append(f"N={n:>3} died valued at {bound:<4} | {name:<18} events {r['events']:>4} (died {r['dies']:>2}) | "
                             f"BLIND tranche mean {r['tranche_mean']:+6.1f}% median {r['tranche_median']:+6.1f}% | "
                             f"whole position: hold {r['hold_mean']:+6.1f}%, with the add {r['with_add_mean']:+6.1f}% of the first stake")
    died = e[e.dies & (e.bound == "last")][["t", "date", "n"]].drop_duplicates(["t", "date"])
    lines.append("Events in stocks that stopped trading inside the horizon: "
                 + ", ".join(f"{r.t} {r.date.date()}" for r in died.itertuples()) if len(died) else "No event stock stopped trading.")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "avgdown_survivorship.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "avgdown_survivorship.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
