"""Make config/round22/us_do_not_hold.csv, the warning beside a small US company (src/lemma/data/do_not_hold.py).

    .venv/bin/python scripts/research/round22/wire_do_not_hold.py

It takes the newest nasdaq_small/do_not_hold_<date>.csv. A newer list is a research run, not an app task: bring round 19's US
price table and the SEC filings of nasdaq_small/ up to date, change the date in the last line of today.py, run
`today.py b` there, then this script. The odds in ODDS of the module come from nasdaq_small/data/sure.txt and dnh_rules.csv."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "config" / "round22" / "us_do_not_hold.csv"


def main() -> None:
    src = max((HERE / "nasdaq_small").glob("do_not_hold_*.csv"))
    rows = list(csv.DictReader(src.open(encoding="utf-8")))
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["as_of", "ticker", "known", "reasons"])
        w.writerows([src.stem[-10:], r["ticker"], r["known"], r["reasons"]] for r in rows)
    print(OUT.name, len(rows), "companies,", OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
