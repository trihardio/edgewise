"""Fetch Binance USDT-M perp 15m klines (data.binance.vision monthly archive, no key) for every point-in-time
top-100 perp member month 2020-10..2026-10 (plus the month before, for warm-up) that the shared 60-coin 15m set
(data/cache/binance_vision/perp_15m) lacks. Parsing reuses scripts/research/crypto_perp_data._frame (same columns,
`taker` = share of quote volume bought at market). Writes data/perp_15m/<SYM>.parquet in this folder.

  .venv/bin/python -I scripts/research/round15/w2_alts_ltf/fetch15.py
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import crypto_perp_data as cpd  # noqa: E402
import crypto_pit_data as pit  # noqa: E402

BV = ROOT / "data" / "cache" / "binance_vision"
OUT = HERE / "data" / "perp_15m"
FIRST, LAST = "2020-10", "2026-10"


def needed() -> dict[str, list[str]]:
    mem = json.loads((BV / "perp_members_100.json").read_text())
    have = {p.stem for p in (BV / "perp_15m").glob("*.parquet")}
    want: dict[str, set[str]] = {}
    for m, syms in mem.items():
        if not FIRST <= m <= LAST:
            continue
        prev = (pd.Period(m, "M") - 1).strftime("%Y-%m")
        for s in syms:
            if s not in have:
                want.setdefault(s, set()).update({m, prev})
    return {s: sorted(v) for s, v in sorted(want.items())}


def one(item: tuple[str, list[str]]) -> tuple[str, int, int]:
    sym, months = item
    out = OUT / f"{sym}.parquet"
    if out.exists():
        return sym, -1, 0
    parts, miss = [], 0
    for m in months:
        raw = pit._get(f"{pit.CDN}/data/futures/um/monthly/klines/{sym}/15m/{sym}-15m-{m}.zip")
        if raw is None:
            miss += 1
            continue
        f = cpd._frame(raw)
        if not f.empty:
            parts.append(f)
    if not parts:
        return sym, 0, miss
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    tmp = out.with_suffix(".tmp")
    df.to_parquet(tmp)
    tmp.replace(out)
    return sym, len(df), miss


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    want = needed()
    print(f"{len(want)} coins, {sum(len(v) for v in want.values())} coin-months", flush=True)
    log = []
    with ThreadPoolExecutor(12) as ex:
        for k, (sym, n, miss) in enumerate(ex.map(one, want.items()), 1):
            log.append({"sym": sym, "rows": n, "missing_months": miss})
            if k % 50 == 0:
                print(k, flush=True)
    pd.DataFrame(log).to_csv(HERE / "data" / "fetch15_log.csv", index=False)
    print("done", flush=True)


if __name__ == "__main__":
    main()
