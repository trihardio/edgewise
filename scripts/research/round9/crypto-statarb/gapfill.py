"""Fill whole missing days in the cached perp 1h klines from data.binance.vision DAILY files.

Data quirk found 2026-12-05: the monthly 1h archive files of many perps (SOL, XRP, FIL, LTC, ... not BTC) lack
2022-02-26..28 and 2022-04-01..02. The daily files `data/futures/um/daily/klines/<SYM>/1h/<SYM>-1h-<DATE>.zip` have them.
For every perp in the panel and every day between its first and last traded day (before --end) with no traded hour,
fetch that day's file (no key; crypto_pit_data._get, generic User-Agent) into gapfill/<SYM>.parquet under the results
folder. A day the daily archive also lacks is logged as still missing (a real halt or a hole in both archives).

  .venv/bin/python -I scripts/research/round9/crypto-statarb/gapfill.py            # design: days before 2024-07-01
"""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

sys.path.insert(0, str(lib.ROOT / "scripts" / "research"))
import crypto_perp_data as cpd  # noqa: E402
import crypto_pit_data as pit  # noqa: E402

GAP = lib.OUT / "gapfill"


def missing_days(sym: str, end: pd.Timestamp) -> list[pd.Timestamp]:
    d = pd.read_parquet(lib.CACHE / "perp_1h" / f"{sym}.parquet")
    d = d[(d.index < end) & (d["quote_volume"] > 0)]
    if d.empty:
        return []
    have = set(d.index.floor("D"))
    return [t for t in pd.date_range(min(have), max(have), freq="D") if t not in have]


def fetch(sym: str, days: list[pd.Timestamp]) -> tuple[str, int, list[str]]:
    parts, miss = [], []
    for t in days:
        raw = pit._get(f"{pit.CDN}/data/futures/um/daily/klines/{sym}/1h/{sym}-1h-{t:%Y-%m-%d}.zip")
        f = cpd._frame(raw) if raw else None
        if f is None or f.empty:
            miss.append(f"{t:%Y-%m-%d}")
        else:
            parts.append(f)
    if parts:
        GAP.mkdir(exist_ok=True)
        out = GAP / f"{sym}.parquet"
        old = [pd.read_parquet(out)] if out.exists() else []
        df = pd.concat(old + parts)
        df[~df.index.duplicated(keep="last")].sort_index().to_parquet(out)
    return sym, sum(len(p) for p in parts), miss


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--end", default=str(lib.CUT.date()))
    run(pd.Timestamp(ap.parse_args().end, tz="UTC"))


def run(end: pd.Timestamp) -> None:
    syms = json.loads((lib.CACHE / "perp_coin_symbols.json").read_text())
    todo = {s: m for s in syms if (m := missing_days(s, end))}
    done = set()
    if GAP.exists():  # days already filled
        for f in GAP.glob("*.parquet"):
            done |= {(f.stem, t) for t in set(pd.read_parquet(f).index.floor("D"))}
    todo = {s: [t for t in m if (s, t) not in done] for s, m in todo.items()}
    todo = {s: m for s, m in todo.items() if m}
    print(len(todo), "perps,", sum(map(len, todo.values())), "missing days", flush=True)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda kv: fetch(*kv), todo.items()))
    log = {s: {"hours_added": n, "still_missing": m} for s, n, m in res}
    (lib.OUT / f"gapfill_{end:%Y-%m-%d}.json").write_text(json.dumps(log, indent=1))
    print("hours added", sum(v["hours_added"] for v in log.values()),
          "| days still missing", sum(len(v["still_missing"]) for v in log.values()))


if __name__ == "__main__":
    main()
