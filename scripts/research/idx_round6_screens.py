"""Round 6 (2026-11-28): quick screens of the researched IDX filters (vault: 2026-11-28 New strategy research) on the
DESIGN set only (entries from 2018-01-01), as post-filters on a strategy's own trades. A post-filter is close to, not
the same as, an entry rule (a filtered-out trade cannot free the stock for a later entry), so a filter that passes here
is rebuilt as a real rule before any holdout look. Holdout trades are dropped before anything is computed.

I1 sector momentum: the stock's IDX-IC sector (today's map, `quant/sectors.py`; applied to all history) ranks in the
   top 3 of 11 by the equal-weight mean 126-session return of its liquid members (20-session average value traded at
   least Rp 1 bn, the junk filter's floor), all read at the signal session's close (the session before the entry fill).
   Sectors with fewer than 3 liquid members that day are not ranked.
I2 continuity: over 252 sessions the stock had more up closes than down closes (unchanged closes count as neither),
   read at the signal session.

  .venv/bin/python scripts/research/idx_round6_screens.py SPEC:I1,I2 [SPEC:I1 ...]   (only the pre-declared pairs)
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h

from edgewise.quant.sectors import sector_map

TZ = "Asia/Jakarta"


def panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    closes, values = {}, {}
    for s in h.universe():
        try:
            df = h.bars(s)
        except Exception:  # noqa: BLE001, S112 - a stock without bars is left out, as in a batch
            continue
        idx = df.index.tz_convert(TZ).normalize().tz_localize(None)
        c = pd.Series(df["close"].to_numpy(), idx)
        v = pd.Series((df["close"] * df["volume"]).to_numpy(), idx)
        closes[s], values[s] = c[~c.index.duplicated()], v[~v.index.duplicated()]
    return pd.DataFrame(closes).sort_index(), pd.DataFrame(values).sort_index()


def sector_rank(px: pd.DataFrame, val: pd.DataFrame, n: int = 126) -> pd.DataFrame:
    """Rank (1 = strongest) of each stock's sector per session; NaN when unranked. Each stock's own sessions only."""
    smap = sector_map()
    sec = pd.Series({s: smap.get(s.split(":")[1]) for s in px.columns})
    ret = px.apply(lambda c: c.dropna() / c.dropna().shift(n) - 1)  # n of the stock's own sessions
    liquid = val.apply(lambda c: c.dropna().rolling(20).mean()) >= 1e9
    ok = ret.where(liquid)
    means, counts = {}, {}
    for name in sorted(set(sec.dropna())):
        cols = sec.index[sec == name]
        means[name], counts[name] = ok[cols].mean(axis=1), ok[cols].notna().sum(axis=1)
    m = pd.DataFrame(means).where(pd.DataFrame(counts) >= 3)
    rk = m.rank(axis=1, ascending=False)
    return pd.DataFrame({s: rk[sec[s]] if sec[s] in rk else pd.Series(float("nan"), rk.index) for s in px.columns})


def continuity(px: pd.DataFrame, n: int = 252) -> pd.DataFrame:
    def one(c: pd.Series) -> pd.Series:
        c = c.dropna()
        d = c.diff()
        return ((d > 0).astype(float).rolling(n).sum() - (d < 0).astype(float).rolling(n).sum()) >= 0
    return px.apply(one)


def signal_day(t: dict) -> pd.Timestamp:
    return pd.Timestamp(t["entry_time"], unit="s", tz="UTC").tz_convert(TZ).normalize().tz_localize(None)


if __name__ == "__main__":
    px, val = panel()
    rank, cont = sector_rank(px, val), continuity(px)
    for arg in sys.argv[1:]:
        path, _, which = arg.partition(":")
        d = [t for t in h.trades(path) if not t["h"]]
        base = h.figures(d, f"DESIGN {Path(path).stem}")
        keep_s, keep_c = [], []
        for t in d:
            col = t["symbol"]
            days = px[col].dropna().index
            pos = days.searchsorted(signal_day(t)) - 1  # the session before the entry fill
            if pos < 0:
                continue
            day = days[pos]
            if rank.at[day, col] <= 3:
                keep_s.append(t)
            if bool(cont.at[day, col]):
                keep_c.append(t)
        print(h.fmt(base))
        if "I1" in which:
            print("  " + h.fmt(h.figures(keep_s, "I1 sector top 3")))
        if "I2" in which:
            print("  " + h.fmt(h.figures(keep_c, "I2 continuity")))
