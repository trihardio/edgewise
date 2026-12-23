"""Bitfinex whales. (1) Margin longs and shorts as timing for BTC and ETH. (2) The public leaderboard: open profit of about 115 named accounts
every 3 hours. An account's position is read from how its open profit moves with the price: change in profit / change in price = BTC held.
Daily decision at 00:00 UTC on values stamped at least 1 hour earlier, held one day, 0.07% a side, real funding.
"""
import itertools
import sys

import numpy as np
import pandas as pd

from ev import D, panel
from stats import log, st, yr

B = D / "bfx"
o, f, q = panel()
px = o[["BTC", "ETH"]].dropna()
days = px.index[px.index.hour == 0]
P = px.loc[days]
fu = f[["BTC", "ETH"]].groupby(f.index.normalize()).sum().reindex(days).fillna(0)
R = (P.shift(-1) / P - 1).fillna(0) - fu


def asof(s, lag="1h"):
    s = s.sort_index()
    return s.reindex(days - pd.Timedelta(lag), method="ffill", tolerance="2D").set_axis(days)


def sim(w, c, cost=.0007):
    w = w.reindex(days).fillna(0)
    return w * R[c] - w.diff().abs().fillna(w.abs()) * cost


def roll(V, first, step=6, k=5):
    out = []
    for a in pd.date_range(first, V.index[-1], freq=f"{step}MS"):
        h = V[V.index < a]
        b = (h.mean() / h.std()).nlargest(k).index
        out.append(V.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=step)), b].mean(axis=1))
    return pd.concat(out)


def show(name, V, first):
    T = pd.DataFrame({k: st(V[k]) for k in V}).T
    log(name, [dict(name=k, **T.loc[k]) for k in T.index])
    print(f"== {name}: {len(T)} versions, median Sharpe {T.sh.median()}, above 0: {(T.sh > 0).mean():.2f}")
    for k in T.sh.sort_values(ascending=False).index[:3]:
        print("  ", k, T.loc[k].to_dict(), yr(V[k]))
    r = roll(V, first)
    print("   rolling best 5:", st(r), yr(r))
    return r


if "margin" in sys.argv:
    V = {}
    CO = sys.argv[2:]
    for c in CO:
        L, S = (pd.read_parquet(B / f"pos_{c}USD_{s}.parquet").pipe(lambda x: x.set_index(pd.to_datetime(x.t, unit="ms").astype("datetime64[ns]")).v) for s in ("long", "short"))
        L, S = asof(L), asof(S)
        print(c, "longs", {y: round(v) for y, v in L.groupby(L.index.year).mean().items()}, "shorts", {y: round(v) for y, v in S.groupby(S.index.year).mean().items()})
        for nm, x in (("long", L), ("short", S), ("share", L / (L + S)), ("net", L - S)):
            for n in (1, 3, 7, 14, 30, 90):
                ch = x - x.shift(n) if nm in ("share", "net") else np.log(x / x.shift(n))
                zz = (ch - ch.rolling(180, min_periods=60).mean()) / ch.rolling(180, min_periods=60).std()
                for how, s in (("sign", np.sign(ch)), ("z1", np.sign(zz) * (zz.abs() > 1))):
                    for side, leg in itertools.product((1, -1), ("ls", "lo")):
                        w = side * s
                        V[f"{c}|{nm}|{n}|{how}|{'follow' if side > 0 else 'fade'}|{leg}"] = sim(w.clip(0) if leg == "lo" else w, c)
        # buying a falling coin: longs up while price down
        for n in (3, 7, 14, 30):
            up, dn = np.log(L / L.shift(n)) > .02, P[c] < P[c].shift(n)
            for h in (3, 7, 14):
                V[f"{c}|dipbuy|{n}|{h}|follow|lo"] = sim((up & dn).astype(float).rolling(h, min_periods=1).max(), c)
                V[f"{c}|ripsell|{n}|{h}|follow|so"] = sim(-((np.log(L / L.shift(n)) < -.02) & ~dn).astype(float).rolling(h, min_periods=1).max(), c)
    V = pd.DataFrame(V)
    V = V[V.index >= "2020-07-01"]
    V.astype("float32").to_parquet(D / "bfx_margin_versions.parquet")
    for c in CO:
        r = show(f"bfx_margin_{c}", V[[k for k in V if k.startswith(c)]], "2022-01-01")
        r.to_frame("ret").to_parquet(D / f"bfx_margin_{c}.parquet")
        print("   held:", st(R[c][r.index]), yr(R[c][r.index]))

