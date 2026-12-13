"""Fill funding the shared cache lacks for an event window (public REST fapi/v1/fundingRate), cached in data/funding.
  .venv/bin/python -I scripts/research/round15/w3_events/fund_fill.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402


def main():
    ev = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    need = {}
    for _, r in ev.iterrows():
        end = r.t + pd.Timedelta(hours=80 if r.fam == "A" else 30)
        f = lib.funding(r.perp)
        if f is None or f.index.max() < min(end, lib.LAST_DAY):
            a, b = need.get(r.perp, (r.t, end))
            need[r.perp] = (min(a, r.t - pd.Timedelta(days=1)), max(b, end))
    print("symbols needing REST funding", len(need))
    for s, (a, b) in need.items():
        lib.fetch_funding(s, a, min(b, lib.LAST_DAY + pd.Timedelta(days=1)))
    still = [s for s in need if lib.funding(s) is None]
    print("still without funding", len(still), still[:20])


if __name__ == "__main__":
    main()
