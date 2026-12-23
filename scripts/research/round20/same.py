"""Is a new strategy the same bet as a round 19 book? `same.py <returns.csv> [...]` prints the closest ones.

Compares daily and weekly returns (`date,ret`) on the days both files have. Weekly matters when two markets close at different hours.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

R19 = Path(__file__).resolve().parents[1] / "round19"
SKIP = ("DEAD", "portfolio/", "polymarket")  # not books: failed ideas and mixes of the others


def load(path: Path) -> pd.Series:
    d = pd.read_csv(path)
    when = pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize()
    r = pd.Series(pd.to_numeric(d.iloc[:, 1]).to_numpy(), index=when).dropna()
    return (1 + r).groupby(level=0).prod() - 1


def compare(new: pd.Series, books: dict[str, pd.Series]) -> pd.DataFrame:
    rows = []
    for name, old in books.items():
        both = pd.concat([new, old], axis=1, join="inner").dropna()
        if len(both) < 60:
            continue
        week = (1 + both).resample("W").prod() - 1
        rows.append((name, both.corr().iloc[0, 1], week.corr().iloc[0, 1], len(both)))
    out = pd.DataFrame(rows, columns=["book", "daily", "weekly", "days"])
    return out.reindex(out[["daily", "weekly"]].abs().max(axis=1).sort_values(ascending=False).index)


if __name__ == "__main__":
    books = {str(p.relative_to(R19)): load(p) for p in sorted(R19.glob("*/returns_*.csv")) if not any(s in str(p) for s in SKIP)}
    for arg in sys.argv[1:]:
        t = compare(load(Path(arg)), books)
        top = t[["daily", "weekly"]].abs().max(axis=1).max() if len(t) else 0
        print(f"{arg}: {'SAME BET as the first line' if top > 0.7 else 'different'} (compared with {len(t)} of {len(books)} files)")
        print(t.head(6).round(2).to_string(index=False))
