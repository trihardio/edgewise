"""Download 1h candles for event coins whose USDT-M perp the shared cache dropped by its name filter.

perp_coin_symbols.json (657) leaves out ANTUSDT, MDTUSDT and DUSDT, which are coin perps (listed in
um_funding_symbols.json) that share a stock/one-letter name. Same source and parser as crypto_perp_data
(data.binance.vision monthly klines, closed candles, < 2026-11-01). Written to data/cache/round10_event_shorts/perp_1h/.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2]))
import crypto_pit_data as pit
import crypto_perp_data as perp
import pandas as pd

OUT = HERE.parents[4] / "data" / "cache" / "round10_event_shorts" / "perp_1h"
OUT.mkdir(parents=True, exist_ok=True)

for sym in sys.argv[1:] or ["ANTUSDT", "MDTUSDT", "DUSDT"]:
    keys = [k for k in pit._list(f"data/futures/um/monthly/klines/{sym}/1h/", False) if k.endswith(".zip")]
    parts = [perp._frame(raw) for k in keys if (raw := pit._get(f"{pit.CDN}/{k}"))]
    parts = [p for p in parts if not p.empty]
    if not parts:
        print(sym, "no data"); continue
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index < perp.END]
    df.to_parquet(OUT / f"{sym}.parquet")
    tr = df[df.quote_volume > 0]
    print(sym, len(keys), "months", len(df), "rows", tr.index.min(), tr.index.max())
