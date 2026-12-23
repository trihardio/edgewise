"""Alt seasons: do chain states (BTC and ETH activity, stablecoin growth, DEX volume) time a basket of the 50 most traded alts, and the round 19 coin rotation?"""
import numpy as np, pandas as pd
from lib import D, H, LAG, st, yr, log
from sig import signals, load
T = H.parents[1] / "round19/trend"; o, c, q = (pd.read_parquet(T / f"data/spotx_{k}.parquet").astype("float32") for k in ("open", "close", "qv"))
for x in (o, c, q): x.index = x.index.tz_localize(None)
bad = {"BTC", "ETH", "USDC", "BUSD", "TUSD", "FDUSD", "USDP", "PAX", "DAI", "EUR", "GBP", "AUD", "UST", "USTC", "USDS", "USDE", "PAXG", "WBTC", "WBETH", "BETH", "XUSD", "BFUSD", "EURI", "AEUR", "RLUSD", "USD1", "XAUT", "TRY", "BRL"}
cols = [k for k in c if k[:-4] not in bad]; q50 = q[cols].rolling(30, min_periods=20).median().shift(1).rank(axis=1, ascending=False) <= 50
r = (o.shift(-1) / o - 1)[cols].fillna(c[cols] / o[cols] - 1).clip(-.95, 3); alt = r.where(q50).mean(axis=1)["2018-01-15":]; pd.DataFrame({"alt50": alt}).to_parquet(D / "alt50.parquet")
rot = pd.read_csv(T / "returns_rotation.csv"); rot = pd.Series(rot.iloc[:, 1].to_numpy(), pd.to_datetime(rot.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize()); print("rotation", st(rot), yr(rot)); print("alt50", st(alt), yr(alt))
b = load("btc"); e = load("eth"); S = pd.concat([signals(b).add_prefix("b_"), signals(e, False).add_prefix("e_")], axis=1).shift(LAG)
btc = ((b.PriceUSD > b.PriceUSD.rolling(100).mean()) * 1.).shift(1); ai = (1 + alt).cumprod(); altup = ((ai > ai.rolling(50).mean()) * 1.).shift(1); rows = []
g0 = (btc.reindex(alt.index) > 0) & (altup > 0); base = alt * g0 - .0025 * g0.astype(float).diff().abs().fillna(0); print("alt50 gated by BTC100 and own 50d", st(base), yr(base))
for nm, y, m in (("alt50|gate", alt, g0), ("alt50|nogate", alt, ~g0), ("rotation", rot, rot != 0)):
    y = y[m.reindex(y.index).fillna(False)]; h = y.index[len(y) // 2]
    for k in S:
        x = S[k].reindex(y.index).dropna(); z = y[x.index]; a = x > 0
        if a.sum() < 80 or (~a).sum() < 80: continue
        kk = np.arange(len(z)) // 10; s1 = (z - z[a].mean()).where(a, 0).groupby(kk).sum() / a.sum(); s0 = (z - z[~a].mean()).where(~a, 0).groupby(kk).sum() / (~a).sum(); t = (z[a].mean() - z[~a].mean()) / np.sqrt(((s1 - s0) ** 2).sum())
        f = lambda w: (z[a & w].mean() - z[~a & w].mean()) * 365 * 100; rows.append((nm, k, round(a.mean(), 2), t, f(z.index < h), f(z.index >= h), z[a].mean() * 36500, z[~a].mean() * 36500))
o = pd.DataFrame(rows, columns="book sig up t half1 half2 on off".split()).round(1); log("alt season look", [dict(name=f"{x.book}|{x.sig}", note=f"t {x.t}") for x in o.itertuples()])
for n, x in o.groupby("book", sort=False): print(n, len(x), "share |t|>2", round((x.t.abs() > 2).mean(), 2)); print(x.reindex(x.t.abs().sort_values(ascending=False).index).head(11).drop(columns="book").to_string(index=False, header=False))
