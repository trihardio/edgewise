"""Reviewer's own daily panel: Binance perps from the raw hourly bars (to 31 October 2026) and miner_all day rows after that; Gate rows as downloaded."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; V = ROOT / "data/cache/binance_vision"; D = H / "data"
G = ROOT / "scripts/research/round20/insider_crypto/data/gate"
S0 = pd.Timestamp("2023-05-01", tz="UTC")
o, h, c, q, f, nb = {}, {}, {}, {}, {}, {}
X10 = ROOT / "data/cache/round10_event_shorts/perp_1h"
R16 = ROOT / "scripts/research/round16/p2_data/binance"; have = {p.name for p in (V / "perp_1h").glob("*.parquet")}
for p in [*sorted((V / "perp_1h").glob("*USDT.parquet")), *(p for p in sorted((R16 / "1h").glob("*USDT.parquet")) if p.name not in have), *(X10 / f"{s}USDT.parquet" for s in ("ANT", "D", "MDT"))]:
    x = pd.read_parquet(p, columns=["open", "high", "close", "quote_volume"], filters=[("time", ">=", S0)])
    if not len(x): continue
    g = x.groupby(x.index.floor("D"))
    s = p.stem; o[s], h[s], c[s], q[s], nb[s] = g.open.first(), g.high.max(), g.close.last(), g.quote_volume.sum(), g.close.count()
    fp = V / "funding_archive" / p.name
    if not fp.exists(): fp = R16 / "funding" / p.name
    if fp.exists():
        y = pd.read_parquet(fp); y = y[y.index >= S0]
        # paid at 00:00 of day t+1 by who held through day t
        f[s] = y.rate.groupby((y.index.round("h") - pd.Timedelta("1h")).floor("D")).sum()
P = {k: pd.DataFrame(v).astype("float32") for k, v in dict(o=o, h=h, c=c, q=q, f=f, nb=nb).items()}
m = pd.read_parquet(ROOT / "data/cache/miner_all/days.parquet")
m["day"] = pd.to_datetime(m.day).dt.tz_localize("UTC") if pd.to_datetime(m.day).dt.tz is None else m.day
print("added from round 16", sorted(set(P["c"]) - {n[:-8] for n in have}), "no funding file", sorted(set(P["c"]) - set(P["f"])))
print("miner", m.day.min(), m.day.max(), m.sym.nunique(), "hourly ends", P["c"].index.max(), P["c"].shape)
m[m.day >= "2026-10-01"].to_parquet(D / "miner_tail.parquet")
for k, v in P.items(): v.to_parquet(D / f"p_{k}.parquet")
fr = []
for p in sorted(G.glob("*.parquet")):
    x = pd.read_parquet(p, columns=["t", "long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users", "lsr_account", "top_long_account", "top_short_account"]); x["coin"] = p.stem; fr.append(x)
x = pd.concat(fr); x.to_parquet(D / "gate.parquet"); print("gate", x.coin.nunique(), x.t.min(), x.t.max(), len(x))
print("funding", pd.read_parquet(ROOT / "data/cache/miner_all/funding.parquet").iloc[[0, -1], :3])
