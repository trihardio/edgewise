"""Venue Fade, average of 128: makes the test's fixture from the reviewer's own events and paths, plays a year of them, or gives the
tested figures of one account.

The review averages the daily returns of 128 separate pots. That average assumes that every pot is filled up again each night, also one that
a coin has nearly emptied. QUSDT rose about tenfold in October 2026 and fell back on the 27th: four such pots then "earned" 200% to 325%
in one day, 10.7% in the average of all. An account that sells a coin once and keeps the units, as the live one does, does not earn that.
`years` counts the same trades with the reviewer's own paths, costs and fills in one account.

From the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_venue_fade_all.py fixture|2026|years
"""
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE / "review_paper_gap"), str(ROOT / "tests"), str(ROOT / "src")]

import pytest
import test_venue_fade_all as T
import vf_sim as V

VENUE = {"U": "upbit", "B": "bithumb", "C": "coinbase"}


def account(ev=None, fill=None):
    """Daily returns of one account: a version's place is a tenth of 1/128 of the account on the day of the sale, and then stays as it is."""
    ev, steps = V.E if ev is None else ev, {}
    for g in V.GRID:
        for k in V.book(g, ev=ev, fill=fill)[1].k:
            v = V.path(k, *g[1:4], fill=fill)
            days = np.append(v[0:len(v) - 1:24], v[-1])
            s = steps.setdefault(V.DAYS.get_loc(V.E.t[k]), np.zeros(32))
            s[:len(days) - 1] += np.diff(np.append(0.0, days[1:])) * 0.1 / len(V.GRID)
    eq, out = np.ones(V.N + 1), np.zeros(V.N)
    for d in range(V.N):
        pnl = sum(eq[a] * steps[a][d - a] for a in range(max(0, d - 31), d + 1) if a in steps)
        out[d], eq[d + 1] = pnl / eq[d], eq[d] + pnl
    return pd.Series(out, V.DAYS)


def pack(ev):
    """The events as the test's Feed reads them, with the daily return of the reviewer's 128 versions in one account on these events alone."""
    first = int(ev.t.min().timestamp()) // 86_400
    want = account(ev).loc[str(ev.t.min().date()):].iloc[:int((ev.t.max() - ev.t.min()).days) + 31]
    out, rows = {}, []
    for i, (k, e) in enumerate(ev.iterrows()):
        day = int(e.t.timestamp()) // 86_400
        rows.append({"venue": VENUE[e.ven], "coin": e.coin, "sym": e.sym, "day": day, "jump": float(e.jump), "qv": float(e.qv)})
        out[f"{i}|coin"] = V.PATH[k].T.astype(np.float32)
        out[f"{day}|hedge"] = V.basket(e.t).astype(np.float32)
    return out | {"meta": json.dumps({"first": first, "events": rows, "want": [round(float(x), 8) for x in want]})}


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "years":
        m = pd.read_parquet(V.D / "vf_min.parquet")
        first = m[m.m == 1].set_index("k").open
        one = {k: first[k] / V.PATH[k][0][0] if k in first.index else 1.0 for k in V.E.index}
        for name, x in (("00:00", account()), ("00:01", account(fill=one))):
            print("one account, sold at", name, V.stat(x), V.yrs(x), "best days", x.nlargest(3).round(4).to_dict(), "worst", x.nsmallest(2).round(4).to_dict())
        x.loc["2022":"2026-11"].rename_axis("date").rename("ret").to_csv(HERE / "returns_venue_fade_one_account.csv")  # the last one: sold at 00:01
        sys.exit()
    a, b = ("2026-07-20", "2026-08-10") if what == "fixture" else (f"{what}-01-01", f"{what}-10-31")
    ev = V.E[(V.E.t >= a) & (V.E.t <= b)]
    print(len(ev), "events", ev.ven.value_counts().to_dict(), "stops", sum(bool((V.PATH[k][1][:720] >= 1.3 * V.PATH[k][0][0]).any()) for k in ev.index))
    z = pack(ev)
    if what == "fixture":
        T.FIX.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(T.FIX, **z)
        print(T.FIX.stat().st_size, "bytes")
    with pytest.MonkeyPatch.context() as mp, tempfile.TemporaryDirectory() as d:
        f, t0 = T.Feed(z, mp, Path(d)), time.time()
        eq, L = f.play()
    got = np.array([eq[k] for k in sorted(eq)]) / 100_000
    want = np.concatenate([[1.0], np.cumprod(1 + np.array(f.meta["want"]))])[:len(got)]
    print(f"account {100 * (got[-1] - 1):.2f}%, reviewer {100 * (want[-1] - 1):.2f}%, largest gap {100 * np.abs(got - want).max():.3f} points, "
          f"daily correlation {np.corrcoef(np.diff(got), np.diff(want))[0, 1]:.5f}, {time.time() - t0:.0f} s, trades {len(L['trades'])}, "
          f"most coins at once {max(x['shorts'] for x in L['days'])}, missed {L['missed']}")
    print([f"{x['day']} {x['venue']} {x['coin']}: {x['what']}" for x in L["log"] if not x["what"].startswith("short ")][:12])
