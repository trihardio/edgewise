"""Real-engine runs under the holdout guard. Worker processes import `lib` first (patched loaders, cut bars), so no
process ever reads a bar from 2024-07-01 on. Trades are cached in data/results/research/crypto_round7/listing/r2/trades."""
from __future__ import annotations

import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402  (must come first)
import pandas as pd  # noqa: E402

r2 = lib.r2
assert r2.MIN_SEG == 8


TRIM = os.environ.get("LISTING_TRIM_PERP") == "1"
if os.environ.get("LISTING_AGE") == "1":
    lib.install_listing_age()
if TRIM:
    r2.pit.load = lib.load_trimmed       # the coin's own bars only (run_coin); the btc()/peer hooks call lib.load directly


def _run(args):
    assert r2.pit.load is (lib.load_trimmed if TRIM else lib.load)
    return r2.run_coin(args)


def all_trades(spec_path: str, coins: list[str], start: str = "2017-08-01", end: str = "2024-07-01", workers: int = 3,
               mode: str = "swing", tag: str = "") -> pd.DataFrame:
    """Every trade (1x and 2x twins, tagged x2) of every coin through the real engine; end is capped at the cut."""
    assert pd.Timestamp(end, tz="UTC") <= lib.CUT
    key = hashlib.sha1((Path(spec_path).read_text() + mode + start + end + tag + ("trim" if TRIM else "") + os.environ.get("LISTING_AGE", "")).encode()).hexdigest()[:12]
    d = r2.OUT / "trades" / f"{Path(spec_path).stem}-{key}"
    d.mkdir(parents=True, exist_ok=True)
    todo = [c for c in coins if not (d / f"{c}.parquet").exists()]
    if todo:
        with ProcessPoolExecutor(workers) as ex:
            for c, t in zip(todo, ex.map(_run, [(spec_path, mode, c, start, end) for c in todo], chunksize=2), strict=True):
                (t if not t.empty else pd.DataFrame({"symbol": []})).to_parquet(d / f"{c}.parquet")
    parts = [pd.read_parquet(d / f"{c}.parquet") for c in coins]
    parts = [p for p in parts if not p.empty and "entry_time" in p]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


if __name__ == "__main__":
    spec = sys.argv[1]
    coins = sorted(lib.listings()["sym"])
    t0 = __import__("time").time()
    t = all_trades(spec, coins)
    print(spec, len(t), "trade rows (1x+2x)", round(__import__("time").time() - t0), "s", t["entry_time"].max())
