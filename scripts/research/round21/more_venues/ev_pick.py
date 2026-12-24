"""Part 2. Hours in which the whole coin market fell or jumped: median 1-hour return of the 60 most traded Binance perps of the month before, 2021 to 2026.
Events: the hour with the largest median range low (or high) against the hour's open, at least 24 h apart. Output data/events.parquet with the coins to fetch."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parents[3] / "data/cache/binance_vision/perp_1h"
O, L, U, Q = {}, {}, {}, {}
for p in sorted(V.glob("*USDT.parquet")):
    x = pd.read_parquet(p, columns=["open", "high", "low", "quote_volume"]); x.index = x.index.tz_localize(None) if x.index.tz is not None else x.index
    x = x[(x.index >= "2020-12-01") & (x.open > 0)]
    if len(x) < 24 * 40: continue
    O[p.stem], L[p.stem], U[p.stem], Q[p.stem] = x.open.astype("float32"), (x.low / x.open - 1).astype("float32"), (x.high / x.open - 1).astype("float32"), x.quote_volume.astype("float32")
L, U, Q = pd.DataFrame(L), pd.DataFrame(U), pd.DataFrame(Q)
m = Q.resample("MS").sum(); mem = {t: m.loc[t - pd.offsets.MonthBegin()].nlargest(60).index for t in m.index[1:]}
dn, up = pd.Series(np.nan, L.index), pd.Series(np.nan, L.index)
for t, c in mem.items():
    i = (L.index >= t) & (L.index < t + pd.offsets.MonthBegin()); dn[i] = L.loc[i, c].median(axis=1); up[i] = U.loc[i, c].median(axis=1)
ev = []
for s, k, n in ((dn, "down", 90), (-up, "up", 40)):
    s = s.dropna().sort_values(); got = []
    for t, x in s.items():
        if all(abs(t - g) >= pd.Timedelta(hours=24) for g in got): got.append(t); ev.append((t, k, abs(x), " ".join(mem[t.normalize().replace(day=1)])))
        if len(got) == n: break
E = pd.DataFrame(ev, columns=["t", "side", "move", "coins"]).sort_values("t"); E.to_parquet(H / "data/events.parquet")
print(L.index[-1], E.groupby([E.t.dt.year, "side"]).move.agg(["size", "min", "max"]).round(3))
