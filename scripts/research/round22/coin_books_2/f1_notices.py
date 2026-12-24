"""Binance notices about a coin's funding rule: what they say, how many, when."""
from sim import *
z = pd.read_parquet(RR / "round21/coin_calendar/data/binance_announcements.parquet"); print(list(z.columns), len(z), z.ts.min(), z.ts.max())
q = z[z.text.str.contains(r"funding rate|settlement freq", case=False, regex=True)].copy(); q["y"] = q.ts.dt.year; print(q.y.value_counts().sort_index().to_dict())
q["t"] = q.text.str.replace(r"\s+", " ", regex=True).str[:230]
for y, g in q.groupby("y"):
    for r in g.sample(min(len(g), 5), random_state=1).itertuples(): print(r.ts, "|", r.t)
q.to_parquet(ME / "data/fund_notices_raw.parquet")
