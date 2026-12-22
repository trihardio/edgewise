"""Checks on route A, design years and older only: average of cells, always-long control, shuffled timing, 2018-20 on spot."""
import numpy as np
import pandas as pd

import facts as X
import score as S
import trend as T

B, fb, alt = T.B, T.fb, T.alt
rows = []


def add(nm, W):
    rows.append(dict(name=nm, **S.judge(B.pnl(W)["2020-09":], fb, alt, B.pnl(W, 2)["2020-09":])))


for side in ("long/flat", "long/short"):
    add(f"average of 6 cells, {side}", sum(T.weights(U, L, side) for U in T.SET.values() for L in T.LB.values()) / 6)
one = T.c.notna()
for u, U in T.SET.items():      # same sizing, always long: what the trend filter has to beat
    s = T.np.sign
    W = T.weights(U, (1,), "long/flat")
    n = (U & T.vol.notna() & (B.F["age"] >= 30))
    k = n.sum(axis=1).clip(lower=1)
    w = (.20 / T.vol).where(n).div(k * np.sqrt((1 + .6 * (k - 1)) / k), axis=0).fillna(0)
    w = w.div(w.abs().sum(axis=1).clip(lower=1), axis=0).rolling(3).mean().shift(1).fillna(0)
    add(f"control: always long {u}", w)
S.show(rows)
pd.DataFrame(rows).to_csv(X.HERE / "out/trend_checks.csv", index=False)

# timing control: the same average long/flat weights, moved in time by 60 to 900 days within the design
W = sum(T.weights(U, L, "long/flat") for U in T.SET.values() for L in T.LB.values()) / 6
W = W["2020-06":]
net, side = B.net.loc[W.index], B.side
real = S.sr(B.pnl(W)["2020-09":])
rng, sh = np.random.default_rng(18), []
for k in rng.integers(60, len(W) - 60, 200):
    V = pd.DataFrame(np.roll(W.to_numpy(), k, axis=0), W.index, W.columns).where(B.P["close"].loc[W.index].notna(), 0)
    sh.append(S.sr(((V * net).sum(axis=1) - (V.diff().abs() * side).sum(axis=1))["2020-09":]))
print(f"shifted timing: real {real:.2f}, shuffled median {np.median(sh):.2f}, 95th {np.quantile(sh, .95):.2f}, beats {np.mean(real > np.array(sh)):.0%}")

# older years, never used to choose anything here (round 2 read them for Donchian): BTC and ETH spot, 0.10% + 2 bps a side
px = pd.DataFrame({k: pd.read_parquet(X.ROOT / f"data/cache/binance_vision/spot_1d/{k}.parquet", columns=["open", "close"]).stack() for k in ("BTCUSDT", "ETHUSDT")})
c, o = px.xs("close", level=1).sort_index(), px.xs("open", level=1).sort_index()
c, o = c[c.index < "2020-09-01"], o[o.index < "2020-09-01"]
vol = np.log(c).diff().rolling(30, min_periods=20).std() * np.sqrt(365)
for lb, L in T.LB.items():
    for sd in ("long/flat", "long/short", "always long"):
        s = sum(np.sign(c / c.shift(n) - 1) for n in L) / 3
        s = s.clip(lower=0) if sd == "long/flat" else s * 0 + 1 if sd == "always long" else s
        w = (s * .20 / vol / (2 * np.sqrt(.8)))
        w = w.div(w.abs().sum(axis=1).clip(lower=1), axis=0).rolling(3).mean().shift(1).fillna(0)
        x = ((w * (o.shift(-1) / o - 1).fillna(0)).sum(axis=1) - (w.diff().abs() * .0012).sum(axis=1))["2018-01":]
        st = X.K.stat(x)
        print(f"2018-01..2020-08 BTC+ETH spot {lb:14} {sd:11} sr{st['sr']:5.2f} yr{st['yr']:6.1f}% dd{st['dd']:5.1f}%  " +
              " ".join(f"{y}:{v:+.0f}" for y, v in (x.groupby(x.index.year).sum() * 100).items()))
