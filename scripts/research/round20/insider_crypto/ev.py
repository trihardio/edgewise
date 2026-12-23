"""Event tools: coin tickers in a post, the 4-hour perp panel, and the return after an event against the coin market.

Clock: an event at time t is traded at the first 4-hour open at least 10 minutes after t (rows of p4_open are bar opens).
Returns are open to open, less funding paid by a long, minus the equal-weight return of all liquid perps (or raw).
"""
import json, re
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

H = Path(__file__).resolve().parent
D = H / "data"
T = H.parents[1] / "round19/trend/data"


def panel(venue="binance"):
    """opens, funding, dollar volume as float32 frames with BASE coin columns (1000SHIB -> SHIB)."""
    n = [c for c in pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names if c.startswith(venue + ":") and c.endswith("USDT")]
    out = []
    for k in ("open", "fund", "qv"):
        x = pd.read_parquet(T / f"p4_{k}.parquet", columns=n).astype("float32")
        x.index = x.index.tz_localize(None).astype("datetime64[ns]")
        x.columns = [re.sub(r"^1(?:000)+", "", c.split(":")[1][:-4]) for c in x.columns]
        x = x.loc[:, ~x.columns.duplicated()]
        p = D / f"dec_{k}.parquet"
        if p.exists():  # December 2026 from the live API; the last days of the archive are replaced
            d = pd.read_parquet(p)
            d.index = d.index.astype("datetime64[ns]")
            d.columns = [re.sub(r"^1(?:000)+", "", c[:-4]) for c in d.columns]
            if k == "fund":  # paid by whoever held the bar that ends then, as in the archive
                d = d.groupby((d.index - pd.Timedelta("1s")).floor("4h")).sum(min_count=1)
            d = d.loc[:, ~d.columns.duplicated()].reindex(columns=x.columns)
            x = pd.concat([x[x.index < d.index[0]], d]).astype("float32")
        out.append(x)
    return out


def posts(ch):
    f = pd.DataFrame(json.loads(x) for x in (D / f"tg_{ch}.jsonl").open(encoding="utf8"))
    f["t"] = pd.to_datetime(f.t).dt.tz_localize(None).astype("datetime64[ns]")
    return f.drop_duplicates("id").sort_values("t").reset_index(drop=True)


def market(o, f, qv, minvol=5e6):
    """4-hour equal-weight return of perps with a 30-day average daily volume over minvol, known before the bar."""
    r = (o.shift(-1) / o - 1).clip(-.8, 3) - f.reindex(o.index).fillna(0)
    liq = qv.rolling(180, min_periods=60).mean().shift(1) * 6 > minvol
    return r, liq, r.where(liq).mean(axis=1)


def fwd(ev, r, m, bars=(1, 6, 18, 42, 84)):
    """ev: frame with t, coin. Adds forward return less the market over the next bars, from the first open 10+ minutes later."""
    ix = r.index.searchsorted(ev.t.to_numpy() + np.timedelta64(10, "m"))
    R, M = r.to_numpy(), m.to_numpy()
    c = r.columns.get_indexer(ev.coin)
    out = ev.copy()
    for b in bars:
        v = np.full(len(ev), np.nan)
        w = v.copy()
        for k, (i, j) in enumerate(zip(ix, c)):
            if j >= 0 and i + b <= len(R) and np.isfinite(R[i, j]):
                v[k] = np.prod(1 + np.nan_to_num(R[i:i + b, j])) - 1
                w[k] = np.prod(1 + np.nan_to_num(M[i:i + b])) - 1
        out[f"r{b}"], out[f"x{b}"] = v, v - w
    return out


def tstat(x, day):
    """mean in % and t over day averages, so many posts on one day count once."""
    x = x.dropna()
    d = x.groupby(day.loc[x.index]).mean()
    return round(x.mean() * 100, 2), round(d.mean() / d.std() * len(d) ** .5, 1) if len(d) > 2 else np.nan, len(x), len(d)


if __name__ == "__main__":
    o, f, q = panel()
    print(o.shape, o.index[0], o.index[-1], o.notna().sum(axis=1).iloc[[0, 5000, -1]].tolist())
    print("USDC" in o, "BTC" in o, "SHIB" in o, "PEPE" in o)
