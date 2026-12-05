"""Fetch the Binance USDT-M funding history of every universe coin's perp that is not cached yet (crypto_pit_data.fetch_funding)."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
from common import ROOT  # noqa: F401

import crypto_pit_data as P

M = P.pit_members(250)
coins = sorted({s for k, v in M.items() if k >= "2020-01" for s in v})
perps = P.perp_symbols()
want = sorted({p for c in coins if (p := P.perp_of(c, perps))})
have = {f[:-8] for f in os.listdir(P.CACHE / "funding")}
miss = [p for p in want if p not in have]
print(len(want), "perps;", len(miss), "to fetch", flush=True)
with ThreadPoolExecutor(8) as ex:
    n = sum(r is not None for r in ex.map(P.fetch_funding, miss))
print("fetched", n, "of", len(miss), "(rest: no funding rows)")
