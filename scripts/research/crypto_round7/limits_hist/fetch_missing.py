"""Fetch the spot 1h bars of every coin that is ever in the point-in-time top 250 from 2020 and has none cached yet."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import crypto_pit_data as P  # noqa: E402

m = P.pit_members(250)
coins = sorted({s for k, v in m.items() if k >= "2020-01" for s in v})
have = {f[:-8] for f in os.listdir(P.CACHE / "spot_1h")}
miss = [s for s in coins if s not in have]
print(len(coins), "coins;", len(miss), "to fetch", flush=True)
P.fetch_all(miss, "1h")
