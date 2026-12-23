"""What does an hourly label mean? Deribit perp file v Binance hourly open/close."""
import pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; D = H.parents[1] / "round19/options/data"
b = pd.read_parquet(H.parents[1] / "round16/p2_data/binance/1h/BTCUSDT.parquet"); p = pd.read_parquet(D / "perp_BTC.parquet").perp; p.index = p.index.as_unit("ns"); b.index = b.index.as_unit("ns")
j = b[["open", "close"]].join(p, how="inner")
for c in ("open", "close"): print("perp label t v Binance", c, "median abs gap bp", round(((j.perp / j[c] - 1).abs().median()) * 1e4, 2))
