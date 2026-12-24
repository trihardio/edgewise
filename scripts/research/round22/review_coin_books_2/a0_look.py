import glob, os
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[4]; r = R / "scripts/research"
def L(p):
    x = pd.read_parquet(p); print("##", p[-60:], x.shape, list(x.columns)[:9], type(x.index).__name__); print(x.iloc[[0, -1]].to_string()[:330])
for p in ["data/cache/round11_positioning/binance_daily/SOLUSDT.parquet", "data/cache/round11_positioning/bybit/SOLUSDT.parquet", "scripts/research/round20/insider_crypto/data/gate/SOL.parquet",
          "scripts/research/round20/insider_crypto/data/okx/SOL.parquet", "scripts/research/round21/more_venues/data/okx/A.parquet", "scripts/research/round21/more_venues/data/gstat/A.parquet",
          "scripts/research/round20/insider_crypto/data/dec_ratio.parquet", "data/cache/lean_okx/ratios.parquet", "data/cache/binance_vision/perp_1h/SOLUSDT.parquet", "data/cache/binance_vision/funding_archive/SOLUSDT.parquet",
          "scripts/research/round20/insider_crypto/data/dec_open.parquet", "scripts/research/round19/trend/data/p4_open.parquet"]:
    try: L(str(R / p)) if "p4_open" not in p and "dec_open" not in p else print(p, pd.read_parquet(R / p).shape, pd.read_parquet(R / p).index[[0, -1]].tolist())
    except Exception as e: print(p, "ERR", repr(e)[:150], [os.path.basename(q) for q in sorted(glob.glob(os.path.dirname(str(R / p)) + "/*"))[:2]])
