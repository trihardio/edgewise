"""R5 at one minute: random 300 coin-days (2021-07..2023) with the Binance premium under -1.5%; Bybit 1m klines from the public API against the cached Binance perp minutes."""
import json
import time
import urllib.request
import numpy as np
import pandas as pd
from common import H, lib

L = pd.read_csv(H / "all1m_design.csv")
ok = {p.stem for p in (H / "cache/bybit_design").glob("*.parquet")}
first = {s: pd.read_parquet(H / f"cache/bybit_design/{s}.parquet", columns=["open"]).index[0] for s in set(L.sym) & ok}
L = L[L.lo & L.sym.isin(first)]
L = L[[pd.Timestamp(d, tz="UTC") > first[s] for s, d in zip(L.sym, L.day)]]
log = pd.read_csv(H / "cache/m1a.log.csv").astype(str)
L = L.merge(log[log.status == "ok"][["sym", "day"]], on=["sym", "day"])
print("coin-days to choose from", len(L), L.day.str[:4].value_counts().to_dict())
S = L.sample(300, random_state=17)
f = H / "cache/bybit1m_s.parquet"
if not f.exists():
    X = []
    for q in S.itertuples():
        a = int(pd.Timestamp(q.day, tz="UTC").timestamp() * 1000)
        for s, e in ((a, a + 720 * 60000 - 1), (a + 720 * 60000, a + 1440 * 60000 - 1)):
            for i in range(6):
                try:
                    r = json.load(urllib.request.urlopen(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={q.sym}&interval=1&start={s}&end={e}&limit=1000", timeout=20))
                    if r["retCode"] == 0:
                        X += [(q.sym, q.day, int(k[0]), float(k[1]), float(k[4]), float(k[6])) for k in r["result"]["list"]]
                        break
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(2 ** i * .5)
            time.sleep(.08)
    pd.DataFrame(X, columns="sym day t bo bc bq".split()).to_parquet(f)
b = pd.read_parquet(f)
b["t"] = pd.to_datetime(b.t, unit="ms", utc=True).astype("datetime64[ns, UTC]")
key = set(zip(S.sym, S.day))
A = []
for p in sorted((H / "cache").glob("m1a.part*")):
    d = pd.read_parquet(p, columns=["t", "sym", "po", "pc", "pq", "so", "sc", "sq"])
    d["day"] = d.t.dt.strftime("%Y-%m-%d")
    A.append(d[[k in key for k in zip(d.sym, d.day)]])
d = pd.concat(A)
d["t"] = d.t.astype("datetime64[ns, UTC]")
d = d.merge(b, on=["sym", "day", "t"], how="left").sort_values(["sym", "day", "t"])
print("matched minutes", d.bo.notna().mean().round(3))
n = len(d) // 1440
M = {k: d[k].to_numpy().reshape(n, 1440) for k in ("po", "pc", "pq", "so", "sc", "sq", "bo", "bc", "bq")}
G, GS = M["pc"] / M["bc"] - 1, M["pc"] / M["sc"] - 1
sl = np.array([lib.coin_class(s) == "major" for s in d.sym.to_numpy()[::1440]])
cost = 2 * (.00105 + 2 * np.where(sl, 2e-4, 1e-3))
print("minutes a day: |Binance-Bybit| > 1%%: %.2f, perp-spot < -1%%: %.2f" % ((np.abs(G) > .01).sum() / n, (GS < -.01).sum() / n))
rows = []
for x in (.005, .0075, .01, .015, .02):
    ev = []
    for i in range(n):
        last = -99
        for t in np.flatnonzero((np.abs(G[i]) > x) & (M["pq"][i] > 5e3) & (M["bq"][i] > 5e3)):
            if t - last >= 60 and t < 1440 - 245:
                ev.append((i, t))
            last = t
    if len(ev) < 5:
        continue
    i, t = np.array(ev).T
    s = np.sign(G[i, t])
    r = dict(x=x * 100, n=len(i), days=len(set(i)), dear=(s > 0).mean() * 100, close=np.nanmean(abs(G[i, t])) * 100, open=np.nanmean(s * (M["po"] / M["bo"] - 1)[i, t + 1]) * 100)
    for h in (1, 5, 15, 60, 240):
        v = s * (M["bo"][i, t + 1 + h] / M["bo"][i, t + 1] - M["po"][i, t + 1 + h] / M["po"][i, t + 1]) - cost[i]
        r[f"net{h}m"] = np.nanmean(v) * 100
        r[f"win{h}m"] = (v[np.isfinite(v)] > 0).mean() * 100
    rows.append(r)
print(pd.DataFrame(rows).round(2).to_string(index=False))
