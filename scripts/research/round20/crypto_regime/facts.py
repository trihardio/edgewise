"""Daily market facts from the round 17 perp archive (682 Binance coins, dead ones in) -> data/facts.parquet. Row d = known at the close of day d."""
import numpy as np, pandas as pd
from lib import D, R19, RES
import importlib.util
sp = importlib.util.spec_from_file_location("fl", R19 / "flowbook/lib.py"); fl = importlib.util.module_from_spec(sp); sp.loader.exec_module(fl)
P = fl.Panel(); B, E = "binance:BTCUSDT", "binance:ETHUSDT"
c, r = P.c, P.c.pct_change(fill_method=None); u = P.uni(150); u80 = P.uni(80)
F = {}
w = lambda n: (c / c.shift(n) - 1).where(u)
for n in (7, 30): F[f"disp{n}"] = w(n).sub(w(n).median(axis=1), axis=0).abs().median(axis=1)          # robust spread between coins
F["breadth30"] = (w(30) > 0).sum(axis=1) / w(30).notna().sum(axis=1)
F["breadth50ma"] = ((c > c.rolling(50, min_periods=30).mean()) & u).sum(axis=1).astype(float) / u.sum(axis=1).replace(0, np.nan)
for n in (7, 30, 90): F[f"btc{n}"] = c[B] / c[B].shift(n) - 1; F[f"altbtc{n}"] = w(n).median(axis=1) - F[f"btc{n}"]
F["btcvol10"], F["btcvol30"] = (r[B].rolling(n).std() * 365 ** .5 for n in (10, 30))
F["altvol30"] = P.vol.where(u).median(axis=1) * 365 ** .5
F["fund7"] = P.fund.where(u80).median(axis=1).rolling(7).mean(); F["fund30"] = P.fund.where(u80).median(axis=1).rolling(30).mean()
F["funddisp"] = (P.fund.where(u80).quantile(.9, axis=1) - P.fund.where(u80).quantile(.1, axis=1)).rolling(7).mean()
qa = P.qv.sum(axis=1); F["liq"] = np.log(qa.rolling(7).mean() / qa.rolling(90).mean()); F["liq_alt"] = 1 - (P.qv[B] + P.qv[E]).rolling(7).mean() / qa.rolling(7).mean()
F["newlist"] = ((P.age >= 1) & (P.age <= 60) & c.notna()).sum(axis=1).astype(float); F["newlist"].iloc[:90] = np.nan
F["taker7"] = (P.taker.where(u80)).median(axis=1).rolling(7).mean()
x = r.where(u80); m = x.mean(axis=1); F["corr30"] = (m.rolling(30).var() / (x.rolling(30, min_periods=20).var().mean(axis=1))) # average pairwise correlation, roughly
zz = r / r.rolling(30, min_periods=20).std(); zz = zz.where(u80); F["corrz"] = (zz.mean(axis=1) ** 2).rolling(20).mean(); F["corr90"] = (zz.mean(axis=1) ** 2).rolling(90, min_periods=60).mean()
F["btcdd"] = c[B] / c[B].rolling(365, min_periods=90).max() - 1
F["topdisp"] = w(7).quantile(.95, axis=1) - w(7).quantile(.5, axis=1)
F = pd.DataFrame(F); F.index = F.index.tz_localize(None).normalize()
s = pd.read_parquet(RES / "round20/onchain/data/ll_stable_total.parquet"); print(s.head(2), s.tail(2), len(s))
F.to_parquet(D / "facts.parquet")
print(F.index[0], F.index[-1], F.shape); print(F.notna().idxmax().to_string()[:900]); print(F.tail(1).T.round(3).to_string())
s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
s = s["all"].reindex(F.index).ffill()
for n in (7, 30, 90): F[f"stab{n}"] = (s / s.shift(n) - 1).shift(1)                                    # one extra day: DefiLlama fills a day late
F.to_parquet(D / "facts.parquet")
print(F.groupby(F.index.year)[["corrz", "newlist", "stab30", "disp7", "disp30", "breadth30", "fund30", "btcvol30", "corr30", "liq", "altbtc90"]].mean().round(4).to_string())

m = F["2025-06":"2026-11"]; print(m.groupby([m.index.year, m.index.month])[["newlist", "corr30", "corrz", "disp7"]].mean().round(3).to_string())
print((u.sum(axis=1)).groupby([u.index.year]).mean().round(0).to_dict())
