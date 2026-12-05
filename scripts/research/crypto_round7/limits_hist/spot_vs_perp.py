"""Do plans made on spot candles match plans made on the perp candles the live bot reads? 600 random (coin, 1h bar) pairs from
coins with a perp in the perp_1h cache, 2022-2026; same for_coin call on each; compare side by side."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import EXTRA, FLAGS, LIVE_BARS, OUT
from gen import PERP, MEMBERS

import crypto_pit_data as P
from edgewise.screener import limits

rng = np.random.default_rng(11)
coins = [c for c in sorted(MEMBERS) if PERP[c] and (P.CACHE / "perp_1h" / f"{PERP[c]}.parquet").exists()]
rows = []
for _ in range(600):
    c = coins[rng.integers(len(coins))]
    sp = P.load(c, "1h")
    pp = pd.read_parquet(P.CACHE / "perp_1h" / f"{PERP[c]}.parquet")
    sp, pp = sp[sp["volume"] > 0], pp[pp["volume"] > 0]
    common = sp.index.intersection(pp.index)
    common = common[(common >= pd.Timestamp("2022-01-01", tz="UTC")) & (common < pd.Timestamp("2026-10-01", tz="UTC"))]
    if len(common) < 100:
        continue
    t = common[rng.integers(len(common))]
    side = "long" if rng.random() < 0.5 else "short"
    out = []
    for d, sym in ((sp, f"BINANCE:{PERP[c]}.P"), (pp, f"BINANCE:{PERP[c]}.P")):
        w = d[d.index <= t].tail(LIVE_BARS)
        out.append(limits.for_coin(sym, w, side, "intraday", 0.0, FLAGS, EXTRA) if len(w) >= 60 else None)
    a, b = out
    rows.append({"coin": c, "side": side, "spot": a is not None, "perp": b is not None,
                 "both": a is not None and b is not None,
                 "same_level": bool(a and b and a["level"] == b["level"]),
                 "entry_bps": abs(a["entry"] / b["entry"] - 1) * 1e4 if a and b else np.nan,
                 "stop_bps": abs(a["stop"] / b["stop"] - 1) * 1e4 if a and b else np.nan})
df = pd.DataFrame(rows)
print(len(df), "pairs; plan on spot", int(df.spot.sum()), "on perp", int(df.perp.sum()), "on both", int(df.both.sum()))
b = df[df.both]
print(f"of plans on both: same level kind {b.same_level.mean():.0%}; entry within 5 bps {(b.entry_bps <= 5).mean():.0%}, within 20 bps {(b.entry_bps <= 20).mean():.0%}; "
      f"stop within 20 bps {(b.stop_bps <= 20).mean():.0%}; median entry gap {b.entry_bps.median():.1f} bps")
print(f"a plan on exactly one of the two: {int((df.spot ^ df.perp).sum())} of {len(df)}")
df.to_csv(OUT / "spot_vs_perp.csv", index=False)
