"""Scout: extra cache facts: member-list shapes, perps alive by year-start, BTC/ETH hour gaps, metrics symbol-days by year (read-only)."""
import json, glob, collections
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "data/cache/binance_vision"
for n in ("perp_members_100", "perp_members_9999", "pit_top40", "pit_top51", "pit_top100", "pit_top250"):
    d = json.loads((C / f"{n}.json").read_text()); ks = sorted(d)
    print(n, "months", len(ks), ks[0], "..", ks[-1], "list sizes min/median/max", min(len(v) for v in d.values()), sorted(len(v) for v in d.values())[len(d)//2], max(len(v) for v in d.values()))
for n in ("perp_coin_symbols", "spot_symbols", "um_funding_symbols"):
    print(n, len(json.loads((C / f"{n}.json").read_text())))
# alive by date (traded bars)
span = {}
for f in sorted((C / "perp_1h").glob("*.parquet")):
    d = pd.read_parquet(f, columns=["quote_volume"]); d = d[d.quote_volume > 0]
    if len(d): span[f.stem] = (d.index.min(), d.index.max())
for y in range(2020, 2027):
    t = pd.Timestamp(f"{y}-07-01", tz="UTC"); print("perps trading on", t.date(), sum(1 for a, b in span.values() if a <= t <= b), end=" | ")
print()
# gaps in BTC/ETH 1h
for s in ("BTCUSDT", "ETHUSDT"):
    ix = pd.read_parquet(C / "perp_1h" / f"{s}.parquet", columns=[]).index
    g = ix.to_series().diff(); big = g[g > pd.Timedelta("1h")]
    print(s, "1h gaps:", [(str(i - v)[:16], str(i)[:16]) for i, v in big.items()][:6])
# metrics symbol-days by year
cnt = collections.Counter(); 
for f in (C / "metrics").glob("*/*.parquet"): cnt[f.stem[:4]] += 1
print("metrics coin-days by year", dict(sorted(cnt.items())))
# hourly folder + funding gaps
fa = [pd.read_parquet(f).index for f in list((C / "funding_archive").glob("*.parquet"))[:200]]
big = sum(int((ix.to_series().diff() > pd.Timedelta("9h")).sum()) for ix in fa); print("funding_archive: >9h gaps in 200 files:", big)
