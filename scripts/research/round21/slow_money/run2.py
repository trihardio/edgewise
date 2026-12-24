"""Second search: breadth of industries as a second dial for stocks, a tilt to the strongest, idle money in bonds, Jakarta and bitcoin."""
import itertools
import sys

import numpy as np
import pandas as pd
from eng import ME, SIDE, features, month_ends, roll, sim, stats, years

X = pd.read_parquet(ME / "data/rets.parquet")
X["JKD"] = (1 + X.JK) / (1 + X.IDR) - 1 - .006 / 252 + .02 / 252  # rupiah index in dollars, fund fee 0.6%, about 2% dividends the index leaves out
X.loc[:"1995-02-01", "JKD"] = np.nan
X.loc[:"2015-01-01", "BTC"] = X.BTC.loc[:"2015-01-01"]
ST = pd.read_parquet(ME / "data/state.parquet")
A = ["SPX", "NDX", "GLD", "ITB", "JKD", "BTC"]
SETS = {"SG": "SPX GLD", "SGI": "SPX GLD ITB", "SNG": "SPX NDX GLD", "NG": "NDX GLD", "SNGI": "SPX NDX GLD ITB", "SNGJ": "SPX NDX GLD JKD", "SGJ": "SPX GLD JKD"}
SETS = {k: v.split() for k, v in SETS.items()}
GRID = list(itertools.product(SETS, ("eq", "ivol"), ("t", "tb", "t2"), (0., .5), (0., 1.), ("cash", "bond"), (.10, .12, .14, .17), (1., 1.5), (1, 3)))


def breadth(days):
    f = ME.parents[1] / "round19/us_leverage/data/49_Industry_Portfolios_daily.csv"
    raw = f.read_text(errors="replace").splitlines()
    h = next(i for i, l in enumerate(raw) if l.startswith(","))
    rows = []
    for l in raw[h + 1:]:
        p = l.split(",")
        if not p[0].strip().isdigit():
            break
        if p[0] >= "19660101":
            rows.append([p[0]] + [float(v) for v in p[1:]])
    t = pd.DataFrame(rows).set_index(0)
    t.index = pd.to_datetime(t.index)
    t = t.where(t > -99) / 100
    lv = np.log1p(t.fillna(0)).cumsum().where(t.notna())
    b = (lv > lv.rolling(210).mean()).where(lv.rolling(210).mean().notna()).mean(axis=1)
    print("industry file ends", t.index[-1].date(), t.shape)
    return b


def feats(btc_from="2018-01-01", dec=None, shift=0, br=None):
    f = features(X, A, dec, state=ST)
    d = X.index[dec]
    f["ok"][:, A.index("BTC")] &= d >= btc_from
    b = br.reindex(X.index).ffill(limit=400).iloc[dec].to_numpy()
    f["breadth"] = np.nan_to_num(b, nan=.5)
    if shift:
        for k in ("trend", "breadth", "mom", "value"):
            f[k] = np.roll(f[k], shift, 0)
    return f


def weights2(f, use, base, dial, value, tilt, idle, tvol, cap, every, btc=0., A=A):
    ok = f["ok"] & np.isin(A, use)
    inv = np.nan_to_num(1 / np.where(ok, f["vol"], np.nan))
    b = np.where(ok, 1., 0.) if base == "eq" else inv
    b = b * (1 + value * f["value"])
    b /= np.maximum(b.sum(1, keepdims=True), 1e-9)
    d = f["trend"].copy()
    st = np.isin(A, ["SPX", "NDX"])
    if dial == "tb":    # stocks: average of own trend and the share of industries above their 10-month average
        d[:, st] = (d[:, st] + f["breadth"][:, None]) / 2
    if dial == "t2":    # money comes back a third at a time only when breadth agrees
        d[:, st] = d[:, st] * np.clip(f["breadth"][:, None] * 1.5, 0, 1)
    if tilt:            # more to what beat bills by most over a year, in units of its own risk
        z = np.where(ok, f["mom"] / f["vol"], np.nan)
        rk = pd.DataFrame(z).rank(axis=1, pct=True).fillna(0).to_numpy()
        b = b * (1 + tilt * (rk - .5))
        b /= np.maximum(b.sum(1, keepdims=True), 1e-9)
    w = b * d
    pv = np.sqrt(np.einsum("ki,kij,kj->k", w, f["cov"], w)) + 1e-9
    w = w * np.minimum(tvol / pv, cap / np.maximum(w.sum(1), 1e-9))[:, None]
    if btc:
        i = A.index("BTC")
        w = w * (1 - btc * f["ok"][:, [i]]) if cap == 1 else w   # room for bitcoin only once it may be held
        w[:, i] = btc * f["trend"][:, i] * f["ok"][:, i]
    if idle == "bond":
        i = A.index("ITB")
        w[:, i] += np.maximum(0, 1 - w.sum(1)) * f["trend"][:, i] * f["ok"][:, i]
    if every > 1:
        w[np.arange(len(w)) % every != 0] = np.nan
    return w


def run(grid, btc=0., cost=1., shift=0, br=None, start="1969-09-01", **k):
    dec = month_ends(X.index, start)
    f = feats(dec=dec, shift=shift, br=br)
    i, rs, ts, last = dec[0] + 1, [], [], []
    for a in range(0, len(grid), 300):
        W = np.stack([weights2(f, SETS[g[0]], *g[1:], btc=btc) for g in grid[a:a + 300]])
        r, t = sim(W, dec, X[A].to_numpy(), X.cash.to_numpy(), np.array([SIDE[a] for a in A]), cost, **k)
        rs.append(r[:, i:].copy())
        ts.append(t)
        last.append(W[:, -3:])
    return X.index[i:], np.concatenate(rs), np.concatenate(ts), np.concatenate(last)


def show(name, d, o, sp, cash):
    for a, b in ((1980, 2026), (1980, 2003), (2004, 2026), (2015, 2026)):
        q = (d.year >= a) & (d.year <= b)
        print(name, a, b, *(" ".join(f"{x} {v:.2f}" for x, v in stats(z[q], cash[q]).items()) for z in (o, sp)), sep=" | ")


if __name__ == "__main__":
    br = breadth(X.index)
    br.rename_axis("d").to_frame("b").to_parquet(ME / "data/breadth.parquet")
    g = pd.DataFrame(GRID, columns="set base dial value tilt idle tvol cap every".split())
    for btc in (0., .05):
        d, r, t, W = run(GRID, btc, br=br)
        sp, cash = X.SPX.loc[d[0]:].to_numpy(), X.cash.loc[d[0]:].to_numpy()
        S = pd.DataFrame([stats(x, cash) for x in r])
        S["turn"] = t
        pd.concat([g, S], axis=1).round(3).to_csv(ME / f"trials_usd2_btc{btc}.csv", index=False)
        if not btc:
            for c in g:
                print(pd.concat([g, S], axis=1).groupby(c)[["cagr", "vol", "sharpe", "dd", "turn"]].mean().round(2).to_string(header=c == "set"))
        for cap in (1., 1.5):
            i = np.flatnonzero(g.cap <= cap)
            o, p = roll(d, r[i], sp)
            show(f"btc {btc} cap {cap}", d, o, sp, cash)
            pd.DataFrame({"date": d, "ret": o})[d.year >= 1980].to_csv(ME / f"data/chain2_b{btc}_c{cap}.csv", index=False)
            print([" ".join(map(str, g.iloc[i[p[y][0]]])) for y in (1980, 2000, 2010, 2020, 2026)])
