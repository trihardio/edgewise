import sys, os, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_runs, lib
L = lib.listings(); coins = sorted(L[L.perp.notna()].sym)
t0 = time.time()
for c in coins[:400]:
    try:
        engine_runs._run(("scripts/research/crypto_round7/listing/finalists/listing-short-1.yaml", "swing", c, "2017-08-01", "2024-07-01"))
    except Exception as e:
        print("ERR", c, type(e).__name__, str(e)[:200])
print("done", len(coins), time.time() - t0)
