"""Daily panels from raw Binance hourly bars and funding stamps. One coin at a time; writes wide float parquet to cache/."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
P2 = HERE.parents[1] / "round16" / "p2_data"
sys.path.insert(0, str(P2))
import panel  # noqa: E402

OUT = HERE / "cache"; OUT.mkdir(exist_ok=True)
DAYS = pd.date_range("2020-01-01", "2026-12-01", freq="D", tz="UTC")
DELAYS = (0, 1, 4, 12)
H = pd.Timedelta(hours=1)

u = panel.universe()
u = u[(u.exchange == "binance") & u.use_series & ~u.not_a_coin]
cols = {k: {} for k in ["qv", "taker", "close", "high", "low", "fsum", "fn", "alive", "zv"] + [f"{a}{k}" for a in ("px", "fp", "hv") for k in DELAYS]}
nofund = []
for s in u.symbol:
    d = panel.load(s, "1h")
    day = d.index.floor("D")
    g = d.groupby(day)
    qv = g.quote_volume.sum()
    cols["qv"][s] = qv.reindex(DAYS)
    ok = d.taker.notna()
    num = (d.taker * d.quote_volume)[ok].groupby(day[ok]).sum()
    cols["taker"][s] = (num / d.quote_volume[ok].groupby(day[ok]).sum()).reindex(DAYS)
    cols["close"][s] = g.close.last().reindex(DAYS)
    cols["high"][s] = g.high.max().reindex(DAYS)
    cols["low"][s] = g.low.min().reindex(DAYS)
    cols["zv"][s] = (d.quote_volume == 0).groupby(day).sum().reindex(DAYS)
    last = d.index[-1] + H
    f = P2 / "binance" / "funding" / f"{s}.parquet"
    if f.exists():
        r = pd.read_parquet(f).rate
        r.index = r.index.round("h")  # stamps carry a few ms of jitter
        r = r[~r.index.duplicated()]
        cols["fsum"][s] = r.groupby(r.index.floor("D")).sum().reindex(DAYS)
        cols["fn"][s] = r.groupby(r.index.floor("D")).size().reindex(DAYS)
    else:
        r = pd.Series(dtype=float); nofund.append(s)
    for k in DELAYS:
        t = DAYS + k * H
        px = d.open.reindex(t)
        # no bar at the hour (hole, or the coin has ended): the last close stands
        prev = d.close.copy(); prev.index = prev.index + H
        stale = prev.reindex(t, method="ffill")
        px = px.where(px.notna(), stale)
        px[(t < d.index[0])] = np.nan
        px.index = DAYS
        cols[f"px{k}"][s] = px
        cols[f"hv{k}"][s] = pd.Series(d.quote_volume.reindex(t).to_numpy(), DAYS)
        if len(r):  # stamps in (D+k, D+1+k]
            lab = (r.index - k * H - pd.Timedelta(seconds=1)).floor("D")
            cols[f"fp{k}"][s] = r.groupby(lab).sum().reindex(DAYS).fillna(0.0)
    cols["alive"][s] = pd.Series(np.asarray((DAYS >= d.index[0]) & (DAYS < last)), DAYS)
for k, v in cols.items():
    x = pd.DataFrame(v, index=DAYS).reindex(columns=list(u.symbol))
    (x.astype(bool) if k == "alive" else x.astype("float64")).to_parquet(OUT / f"{k}.parquet")
print("coins", len(u), "no funding", nofund)
