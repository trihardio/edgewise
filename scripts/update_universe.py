"""Refresh the index constituent lists the heatmap uses: `python scripts/update_universe.py`.

Writes config/universe/sp500.csv and config/universe/lq45.csv. Each file starts with `# key: value`
lines that name its source and the day it was fetched, so a list is never from memory.
Index membership changes a few times a year; re-run this after a rebalance.
"""

from __future__ import annotations

import csv
import io
import json
import re
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "config" / "universe"
UA = {"User-Agent": "universe-fetch/1.0"}

SP500_CSV = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
SP500_COMMITS = ("https://api.github.com/repos/datasets/s-and-p-500-companies/commits"
                 "?path=data/constituents.csv&per_page=1")
LQ45_API = "https://id.wikipedia.org/w/api.php?action=parse&page=Indeks_LQ45&prop=wikitext|revid&format=json"
LQ45_REV = ("https://id.wikipedia.org/w/api.php?action=query&prop=revisions&titles=Indeks_LQ45"
            "&rvprop=timestamp&format=json")


def get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8")


def write(name: str, header: dict[str, str], columns: list[str], rows: list[list[str]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    for k, v in header.items():
        buf.write(f"# {k}: {v}\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    w.writerows(rows)
    (OUT / name).write_text(buf.getvalue(), encoding="utf-8")
    print(f"wrote config/universe/{name} · {len(rows)} rows")


def sp500(today: str) -> None:
    rows = list(csv.DictReader(io.StringIO(get(SP500_CSV))))
    out = [[r["Symbol"].strip(), r["Security"].strip(), r["GICS Sector"].strip()] for r in rows]
    if not 480 <= len(out) <= 520 or any(not c for r in out for c in r):
        raise SystemExit(f"S&P 500 list looks wrong ({len(out)} rows or an empty cell); nothing written")
    updated = json.loads(get(SP500_COMMITS))[0]["commit"]["committer"]["date"][:10]
    write("sp500.csv", {
        "list": "S&P 500 constituents with GICS sector",
        "source": SP500_CSV,
        "upstream": "that dataset is scraped from en.wikipedia.org/wiki/List_of_S%26P_500_companies",
        "source_updated": updated, "fetched": today,
    }, ["symbol", "name", "sector"], sorted(out))


def lq45(today: str) -> None:
    text = json.loads(get(LQ45_API))["parse"]["wikitext"]["*"]
    table = text[text.index("{|"):text.index("|}", text.index("{|"))]
    pairs = re.findall(r"^\|\s*([A-Z]{4})\s*\n\|\s*(.+?)\s*$", table, re.MULTILINE)
    out = []
    for code, cell in pairs:
        link = re.match(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", cell)  # [[Page|Shown name]] → shown name
        out.append([code, (link.group(1) if link else cell).strip()])
    if len(out) != 45 or len({c for c, _ in out}) != 45:
        raise SystemExit(f"LQ45 list has {len(out)} rows, expected 45; nothing written")
    pages = json.loads(get(LQ45_REV))["query"]["pages"]
    revised = next(iter(pages.values()))["revisions"][0]["timestamp"][:10]
    write("lq45.csv", {
        "list": "LQ45 constituents (Indonesia Stock Exchange)",
        "source": "https://id.wikipedia.org/wiki/Indeks_LQ45",
        "source_updated": revised, "fetched": today,
        "caveat": "the page does not state which review period its table shows, so it can lag IDX's "
                  "current list; sectors are not in this file (the heatmap takes them from Yahoo Finance)",
    }, ["symbol", "name"], sorted(out))


def main() -> int:
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    for fn in (sp500, lq45):
        try:
            fn(today)
        except OSError as e:
            print(f"{fn.__name__}: could not reach the source ({e}); the existing file is kept", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
