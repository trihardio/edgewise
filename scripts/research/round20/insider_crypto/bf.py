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
    for c in ("BTC", "ETH"):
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
    for c in ("BTC", "ETH"):
        r = show(f"bfx_margin_{c}", V[[k for k in V if k.startswith(c)]], "2022-01-01")
        r.to_frame("ret").to_parquet(D / f"bfx_margin_{c}.parquet")
        print("   held:", st(R[c][r.index]), yr(R[c][r.index]))

if "board" in sys.argv:
    b = pd.read_parquet(B / "board_btc.parquet").drop_duplicates(["t", "user", "rank"])
    b["ts"] = pd.to_datetime(b.t, unit="ms").astype("datetime64[ns]")
    b = b[b.user != "-"]
    print("rows", len(b), "users", b.user.nunique(), b.ts.min(), b.ts.max(), "names a snapshot", round(b.groupby("t").size().mean()))
    u = pd.Index(sorted(b.user.unique()))
    W = b.drop_duplicates(["ts", "user"]).pivot(index="ts", columns="user", values="v").astype("float32")
    W = W.resample("3h").last()
    p3 = px.BTC.resample("1h").ffill().reindex(W.index, method="ffill", tolerance="4h")
    # Bitfinex price at the stamp: 4-hour opens are too coarse, so solve price change from the biggest steady account instead if needed
    dp, dv = p3.diff(), W.diff()
    q3 = dv.div(dp.where(dp.abs() / p3 > .003), axis=0)
    med = q3.rolling(16, min_periods=4).median()
    mad = (q3 - med).abs().rolling(16, min_periods=4).median()
    good = (mad < .5 * med.abs())
    Q = med.where(good & W.notna())
    print("share of account rows with a readable position", round(float(good.where(W.notna()).stack().mean()), 2), "median |BTC|", round(float(Q.abs().stack().median()), 1))
    net, gross = Q.sum(axis=1), Q.abs().sum(axis=1)
    n_l, n_s = (Q > 0).sum(axis=1), (Q < 0).sum(axis=1)
    big = W.rank(axis=1, ascending=False) <= 10
    F = {"net/gross": net / gross, "count": (n_l - n_s) / (n_l + n_s), "top10": Q.where(big).sum(axis=1) / Q.where(big).abs().sum(axis=1), "names": W.notna().sum(axis=1) * 1.0, "profit": W.clip(lower=0).sum(axis=1)}
    seen = W.notna().cumsum()
    vet = seen.shift(1) > 240  # on the board for 30 days or more before now
    F["veterans"] = Q.where(vet).sum(axis=1) / Q.where(vet).abs().sum(axis=1)
    V = {}
    for nm, x in F.items():
        x = asof(x.dropna())
        for n in (0, 1, 3, 7, 30):
            y = x if n == 0 else x - x.shift(n)
            zz = (y - y.rolling(120, min_periods=40).mean()) / y.rolling(120, min_periods=40).std()
            for how, s in (("sign", np.sign(y) if not (n == 0 and nm in ("names", "profit")) else np.sign(zz)), ("z", (zz / 2).clip(-1, 1)), ("z1", np.sign(zz) * (zz.abs() > 1))):
                for side in (1, -1):
                    V[f"{nm}|{n}|{how}|{'follow' if side > 0 else 'fade'}"] = sim(side * s, "BTC")
    V = pd.DataFrame(V)
    V = V[V.index >= "2020-07-01"]
    V.astype("float32").to_parquet(D / "bfx_board_versions.parquet")
    pd.DataFrame({k: asof(x.dropna()) for k, x in F.items()}).to_parquet(D / "bfx_board_facts.parquet")
    r = show("bfx_board", V, "2022-01-01")
    r.to_frame("ret").to_parquet(D / "bfx_board.parquet")
