"""Bitfinex leaderboard, sparse version: read each named account's BTC position from how its open profit moves with the price, 2020 to 2026.

Facts per 3-hour stamp: net / gross of readable accounts, of the ten largest profits, of accounts on the board for 30+ days before ("veterans"),
of accounts whose profit grew over their own earlier life ("proven"). Traded once a day at 00:00 UTC on stamps at least 1 hour old.
"""
import numpy as np
import pandas as pd

import bf
from bf import B, D, asof, show, sim
from stats import st, yr

b = pd.read_parquet(B / "board_btc.parquet").drop_duplicates(["t", "user"])
b = b[b.user.notna() & (b.user != "-")].sort_values(["user", "t"]).reset_index(drop=True)
h = pd.read_parquet(D.parents[1] / "crypto_regime/data/hr_mk.parquet", columns=["btc"]).btc
h.index = h.index.tz_localize(None).astype("datetime64[ns]")
if h.abs().median() < 1:  # hourly returns: rebuild a price
    h = (1 + h.fillna(0)).cumprod().shift(1).fillna(1.0) * 7500
ts = pd.to_datetime(b.t, unit="ms").astype("datetime64[ns]") + pd.Timedelta("3h")  # the stamp is the start of the window: values are from its end
b["p"] = h.reindex(ts).to_numpy()
b["ts"] = ts
print("rows", len(b), "users", b.user.nunique(), ts.min(), ts.max(), "names a stamp", round(b.groupby("t").size().mean()), "priced", round(b.p.notna().mean(), 3))
g = b.groupby("user", sort=False)
same = (g.t.diff() == 3 * 3600 * 1000)
dv, dp = g.v.diff().where(same), g.p.diff().where(same)
b["q"] = (dv / dp).where((dp.abs() / b.p) > .002)
r = b.groupby("user", sort=False).q.rolling(16, min_periods=4)
b["med"] = r.median().to_numpy()
b["dev"] = (b.q - b.med).abs()
b["mad"] = b.groupby("user", sort=False).dev.rolling(16, min_periods=4).median().to_numpy()
b["Q"] = b.med.where(b.mad < .5 * b.med.abs())
b["n"] = g.cumcount()
b["earned"] = dv.fillna(0).groupby(b.user, sort=False).cumsum() - dv.fillna(0)
print("rows with a readable position", round(b.Q.notna().mean(), 2), "median |BTC|", round(b.Q.abs().median(), 1), "longs", round((b.Q.dropna() > 0).mean(), 2))
b["rk"] = b.groupby("t").v.rank(ascending=False)
F = {}
for nm, k in (("all", b.n >= 0), ("top10", b.rk <= 10), ("veterans", b.n > 240), ("proven", (b.n > 80) & (b.earned > 1e5)), ("newcomers", b.n < 40)):
    x = b[k & b.Q.notna()]
    F[nm] = x.groupby("ts").Q.sum() / x.groupby("ts").Q.apply(lambda s: s.abs().sum())
    if nm in ("all", "proven"):
        F[nm + "_heads"] = np.sign(x.Q).groupby(x.ts).mean()
F["profit"] = np.log(b[b.v > 0].groupby("ts").v.sum())
F["names"] = b.groupby("ts").size() * 1.0
A = pd.DataFrame({k: asof(x.dropna()) for k, x in F.items()})
A.to_parquet(D / "bfx_board_facts.parquet")
print("mean net/gross by year\n", A.groupby(A.index.year)[["all", "top10", "proven", "newcomers"]].mean().round(2).T.to_string())
V = {}
for nm in A:
    x = A[nm]
    for n in (0, 1, 3, 7, 30):
        y = x if n == 0 else x - x.shift(n)
        z = (y - y.rolling(120, min_periods=40).mean()) / y.rolling(120, min_periods=40).std()
        for how, s in (("sign", np.sign(z) if n == 0 and nm in ("names", "profit") else np.sign(y)), ("z", (z / 2).clip(-1, 1)), ("z1", np.sign(z) * (z.abs() > 1))):
            for side in (1, -1):
                V[f"{nm}|{n}|{how}|{'follow' if side > 0 else 'fade'}"] = sim(side * s, "BTC")
V = pd.DataFrame(V)
V = V[(V.index >= "2020-07-01") & (V.index < "2026-11-30")]
r = show("bfx_board", V, "2022-01-01")
print("   BTC held:", st(bf.R.BTC[r.index]), yr(bf.R.BTC[r.index]))
r.to_frame("ret").to_parquet(D / "bfx_board.parquet")
