"""Donchian v3 and Crash Rebound v2 (strategies/*.yaml, read only) through the real engine on cut bars: their trades for the
overlap check. Cached by engine_check in OUT/r2cache."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, engine_check as ec, versions as V
if __name__ == "__main__":
    P = V.panel()
    coins = sorted(set(P.sym))
    for y in ("crypto-trend-donchian-v3", "crypto-crash-rebound-v2"):
        t = ec.engine_trades(str(lib.ROOT / "strategies" / f"{y}.yaml"), coins, workers=1)
        t.to_parquet(lib.OUT / f"baseline_{y}.parquet")
        print(y, len(t), flush=True)
