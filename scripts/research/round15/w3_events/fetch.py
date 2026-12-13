"""Fetch the 1m perp bars every event window needs (data.binance.vision; month zip and public REST as fallbacks).
  .venv/bin/python -I scripts/research/round15/w3_events/fetch.py [events|controls]
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

H = pd.Timedelta(hours=1)


def windows(ev: pd.DataFrame) -> list[tuple[str, pd.Timestamp]]:
    out = []
    for _, r in ev.iterrows():
        a = r.t - 27 * H
        b = r.t + (76 * H if r.fam == "A" else 26 * H)
        out += [(r.perp, d) for d in pd.date_range(a.floor("D"), b.floor("D"), freq="D")]
    return out


def main():
    ev = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    pairs = windows(ev)
    print("symbol-days", len(set(pairs)), flush=True)
    lib.fetch_many(pairs, workers=10)
    have = sum((lib.M1 / s / f"{d:%Y-%m-%d}.parquet").exists() for s, d in set(pairs))
    none = sum((lib.M1 / s / f"{d:%Y-%m-%d}.none").exists() for s, d in set(pairs))
    print("have", have, "none", none, flush=True)


if __name__ == "__main__":
    main()
