"""Is a new strategy the same bet as a book of rounds 19 to 22? `same.py <returns.csv> [...]` prints the closest ones."""
from __future__ import annotations

import sys
from pathlib import Path

ROUNDS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUNDS / "round20"))
import same as r20

if __name__ == "__main__":
    files = [p for r in ("round19", "round20", "round21", "round22") for p in sorted((ROUNDS / r).glob("*/returns_*.csv"))]
    books = {}
    for p in files:
        if not any(s in str(p) for s in r20.SKIP):
            try:
                books[str(p.relative_to(ROUNDS))] = r20.load(p)
            except Exception as e:
                print(f"skipped {p.name}: {e}", file=sys.stderr)
    for arg in sys.argv[1:]:
        t = r20.compare(r20.load(Path(arg)), books)
        top = t[["daily", "weekly"]].abs().max(axis=1).max() if len(t) else 0
        print(f"{arg}: {'SAME BET as the first line' if top > 0.7 else 'different'} (compared with {len(t)} of {len(books)} files)")
        print(t.head(6).round(2).to_string(index=False))
