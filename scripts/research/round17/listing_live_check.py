"""Which Crypto Listing Decay Short signals did December 2026 hold (live rule, Binance perps with a spot listing)?"""
import json
import time

import numpy as np
import pandas as pd

from edgewise.forwardtest import flow_book as fb
from edgewise.strategies import expr

now = pd.Timestamp(time.time(), unit="s", tz="UTC").floor("D")
syms = fb.coins()
st = fb._many(lambda s: expr._spot_start(f"BINANCE:{s}.P"), syms)
first = {s: pd.Timestamp(v[0], tz="UTC") for s, v in st.items() if v is not None and len(v)}
young = {s: d for s, d in first.items() if d >= now - pd.Timedelta(days=50)}
print(f"{len(syms)} perps, {len(first)} with a spot listing, {len(young)} listed on spot in the last 50 days:", {s[:-4]: str(d.date()) for s, d in young.items()})
paper = json.load(open("data/portfolio/paper.json"))
took = {(t["symbol"].split(":")[1].removesuffix(".P"), pd.Timestamp(t["opened"], unit="s", tz="UTC").date()) for k in ("trades", "positions")
        for t in paper[k] if "listing-decay" in str((t.get("setup") or {}).get("spec"))}
for s, d0 in sorted(young.items(), key=lambda x: x[1]):
    b = pd.DataFrame(fb._klines(s)).iloc[:, :5].astype(float)
    b.index = pd.to_datetime(b[0], unit="ms", utc=True)
    b = b[b.index < now]
    age = (b.index - d0).days
    sig = b.index[(age >= 10) & (age <= 24) & (b[4] < b[4].shift(1)) & (np.arange(len(b)) >= 5)]
    sig = sig[sig >= "2026-12-05"]
    print(f"{s:14} spot {d0.date()} perp bars {len(b)} signal days {[f'{x:%m-%d}' for x in sig]} | bot took {[str(d)[5:] for c, d in took if c == s]}")
