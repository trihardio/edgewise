"""Bar sanity before any result (brief): per family and year, the share of flat 1m bars (o=h=l=c), zero or negative
prices, missing minutes inside each cached day, and the symbol-days with no file (and why).
  .venv/bin/python -I scripts/research/round15/w3_events/sanity.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402
import lib  # noqa: E402


def main():
    ev = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    rows, none = [], []
    for fam, g in ev.groupby("fam"):
        for s, d in sorted(set(fetch.windows(g))):
            f = lib.M1 / s / f"{d:%Y-%m-%d}.parquet"
            if not f.exists():
                none.append((fam, s, d.date(), "after archive end" if d > lib.LAST_DAY else "no bars"))
                continue
            x = pd.read_parquet(f)
            flat = ((x.open == x.high) & (x.high == x.low) & (x.low == x.close)).sum()
            zero = (x[["open", "high", "low", "close"]] <= 0).any(axis=1).sum()
            span = min(1440, int((x.index[-1] - x.index[0]).total_seconds() // 60) + 1)
            rows.append((fam, d.year, len(x), flat, zero, span - len(x), (x.quote_volume == 0).sum()))
    R = pd.DataFrame(rows, columns=["fam", "year", "bars", "flat", "zero_px", "missing_in_span", "zero_qv"])
    g = R.groupby(["fam", "year"]).sum()
    g["flat_pct"] = (100 * g.flat / g.bars).round(2)
    g["missing_pct"] = (100 * g.missing_in_span / (g.bars + g.missing_in_span)).round(2)
    out = g[["bars", "flat_pct", "zero_px", "missing_pct", "zero_qv"]]
    out.to_csv(Path(__file__).parent / "out" / "sanity.csv")
    N = pd.DataFrame(none, columns=["fam", "perp", "day", "why"])
    N.to_csv(Path(__file__).parent / "out" / "sanity_missing_days.csv", index=False)
    print(out.to_string())
    print(N.groupby(["fam", "why"]).size().to_string())


if __name__ == "__main__":
    main()
