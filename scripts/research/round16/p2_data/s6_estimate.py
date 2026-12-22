"""Task 6: measured cost of a 5-minute and a 1-minute all-coin Binance panel, and of the Bybit-only coins, without building them.
Exact zip sizes and month counts come from the archive listing (inventory.json); rows from the 15m panel just built;
throughput, parse speed and parquet bytes per row from a calibration sample of 80 real 1m and 80 real 5m monthly zips
(downloaded to memory, checksum checked, parsed, one parquet written to logs/ and deleted). Writes estimate.json.

  .venv/bin/python -I scripts/research/round16/p2_data/s6_estimate.py
"""
from __future__ import annotations

import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from s2_fetch_binance import month_zip  # noqa: E402


def calibrate(iv: str, picks: list[tuple[str, str, int]]) -> dict:
    t0 = time.time()
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda p: (p, month_zip("klines", p[0], iv, p[1])), picks))
    dl = time.time() - t0
    got = [(p, raw) for p, (raw, st) in res if raw is not None]
    zbytes = sum(len(raw) for _, raw in got)
    t1 = time.time()
    frames = [c.parse_zip(raw) for _, raw in got]
    parse = time.time() - t1
    rows = sum(len(f) for f in frames)
    tmp = c.HERE / "logs" / f"_calib_{iv}.parquet"
    big = pd.concat(frames)
    big = big[~big.index.duplicated()].sort_index()
    t2 = time.time()
    big.to_parquet(tmp)
    write = time.time() - t2
    size = tmp.stat().st_size
    tmp.unlink()
    return {"files": len(got), "of": len(picks), "states": pd.Series([st for _, (_, st) in res]).value_counts().to_dict(),
            "download_s": dl, "files_per_s": len(picks) / dl, "zip_mb_per_s": zbytes / dl / 1e6, "zip_bytes": zbytes, "rows": rows,
            "parse_rows_per_s": rows / parse, "parquet_bytes_per_row": size / len(big), "write_rows_per_s": len(big) / write,
            "rows_per_zip_byte": rows / zbytes}


def main() -> None:
    inv = json.loads((c.HERE / "inventory.json").read_text())
    meta = pd.read_csv(c.HERE / "inventory.csv")
    coins = meta.loc[(meta["kind"] == "usdt_perp") & (meta["class"] == "coin"), "symbol"].tolist()
    out: dict = {"coins": len(coins)}
    rnd = random.Random(16)
    per15 = {s: len(pd.read_parquet(c.HERE / "binance" / "15m" / f"{s}.parquet", columns=["close"])) for s in coins
             if (c.HERE / "binance" / "15m" / f"{s}.parquet").exists()}
    rows15 = sum(per15.values())
    out["rows_15m_panel"] = rows15
    out["rows_1h_panel"] = sum(len(pd.read_parquet(c.HERE / "binance" / "1h" / f"{s}.parquet", columns=["close"])) for s in coins
                               if (c.HERE / "binance" / "1h" / f"{s}.parquet").exists())
    out["panel_gb"] = {iv: sum(p.stat().st_size for p in (c.HERE / "binance" / iv).glob("*.parquet")) / 1e9 for iv in ("1h", "15m", "funding")}
    for iv, mult in (("5m", 3), ("1m", 15)):
        months = {s: [(m, sz) for m, sz in inv[s][iv] if m <= c.LAST_MONTH] for s in coins}
        m15 = {s: {m for m, _ in inv[s]["15m"] if m <= c.LAST_MONTH} for s in coins}
        n_files = sum(len(v) for v in months.values())
        zbytes = sum(sz for v in months.values() for _, sz in v)
        diff = sum(1 for s in coins if {m for m, _ in months[s]} != m15[s])
        pool = [(s, m, sz) for s in coins for m, sz in months[s]]
        picks = [(s, m, sz) for s, m, sz in rnd.sample(pool, 80)]
        cal = calibrate(iv, picks)
        rows = rows15 * mult
        out[iv] = {"archive_files": n_files, "requests_incl_checksum": 2 * n_files, "zip_gb": zbytes / 1e9, "coins_with_different_months_than_15m": diff,
                   "rows": rows, "calibration": cal,
                   "download_hours_by_files": n_files / cal["files_per_s"] / 3600,
                   "download_hours_by_bytes": zbytes / (cal["zip_mb_per_s"] * 1e6) / 3600,
                   "parse_cpu_hours_1_worker": rows / cal["parse_rows_per_s"] / 3600,
                   "parquet_gb": rows * cal["parquet_bytes_per_row"] / 1e9,
                   "largest_coin_rows": max(per15.values()) * mult}
    (c.HERE / "estimate.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v if not isinstance(v, dict) else {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if a != "calibration"})
                      for k, v in out.items()}, default=str)[:3500])


if __name__ == "__main__":
    main()
