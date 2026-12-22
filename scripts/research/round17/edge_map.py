"""Round 17 edge map: which daily facts about a coin predict its next days, before any entry, stop or target exists?

DESIGN YEARS ONLY (entries before 2024-01-01). Signal on day t's close, position from day t+1's open for h days.
Universe on day t: 30-day median quote volume rank <= top and >= $2M, 30+ days old (young coins: see the age rows).
Per date: rank IC against the forward return minus the universe mean, and the top-fifth minus bottom-fifth return
(simple, equal weight, funding included, before costs). Dates are h days apart, so the t-stat has no overlap.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent / "data"
END = pd.Timestamp("2024-01-01", tz="UTC")


def load():
    P = {k: pd.read_parquet(D / f"{k}.parquet") for k in ("open", "high", "low", "close", "qv", "taker", "fund")}
    cols = P["close"].columns
    return {k: v.reindex(columns=cols).astype(float) for k, v in P.items()}


def features(P):
    c, h, lo, qv, f = P["close"], P["high"], P["low"], P["qv"], P["fund"]
    r = c.pct_change(fill_method=None)
    btc = r["binance:BTCUSDT"]
    beta = (r.rolling(60, min_periods=30).cov(btc)).div(btc.rolling(60, min_periods=30).var(), axis=0)
    resid = r - beta.shift(1).mul(btc, axis=0)
    age = c.notna().cumsum().where(c.notna())
    F = {f"ret{n}": c / c.shift(n) - 1 for n in (1, 3, 7, 14, 30, 90)}
    F |= {f"resid{n}": resid.rolling(n, min_periods=n).sum() for n in (7, 30)}
    F["vol30"] = r.rolling(30, min_periods=20).std()
    F["ivol30"] = resid.rolling(30, min_periods=20).std()
    F["max1d_30"] = r.rolling(30, min_periods=20).max()
    F["high90"] = c / h.rolling(90, min_periods=30).max()
    F["low90"] = c / lo.rolling(90, min_periods=30).min()
    F["fund3"] = f.rolling(3, min_periods=2).mean()
    F["fund14"] = f.rolling(14, min_periods=10).mean()
    F["taker7"] = P["taker"].rolling(7, min_periods=5).mean()
    F["volshock"] = np.log(qv.rolling(3).mean() / qv.rolling(30, min_periods=20).median())
    F["qv_trend"] = np.log(qv.rolling(30, min_periods=20).median() / qv.shift(60).rolling(30, min_periods=20).median())
    F["size"] = np.log(qv.rolling(30, min_periods=20).median())
    F["beta60"] = beta
    F["clv"] = ((c - lo) / (h - lo)).where(h > lo).rolling(5, min_periods=4).mean()
    F["age"] = age
    return F, age


def fwd(P, h):
    """Return of a long from the next open, held h days, minus funding paid. A coin that dies is held to its last close."""
    o, c = P["open"], P["close"]
    ent = o.shift(-1)
    last = c.ffill(limit=h + 1)
    ex = o.shift(-1 - h).fillna(last.shift(-h))
    fu = P["fund"].fillna(0).rolling(h).sum().shift(-h)
    return ex / ent - 1 - fu


def run(P, F, U, h, start, end):
    y = fwd(P, h)
    dates = [d for d in y.index[::h] if start <= d < end - pd.Timedelta(days=h + 1)]
    rows = {k: [] for k in F}
    for d in dates:
        u = U.loc[d]
        yy = y.loc[d][u].dropna()
        if len(yy) < 25:
            continue
        for k, m in F.items():
            x = m.loc[d].reindex(yy.index).dropna()
            if len(x) < 25:
                continue
            z = yy[x.index]
            rk = x.rank(pct=True)
            rows[k].append((d, np.corrcoef(rk, z.rank())[0, 1], z[rk > .8].mean() - z[rk <= .2].mean(),
                            z[rk > .8].mean() - z.mean(), z.mean() - z[rk <= .2].mean()))
    out = []
    for k, v in rows.items():
        a = pd.DataFrame(v, columns=["d", "ic", "ls", "top", "bot"]).set_index("d")
        if len(a) < 20:
            continue
        t = lambda s: s.mean() / s.std() * np.sqrt(len(s))  # noqa: E731
        yr = np.sign(a["ic"].groupby(a.index.year).mean())
        out.append((k, len(a), a.ic.mean(), t(a.ic), a.ls.mean() * 100, t(a.ls), a.top.mean() * 100, a.bot.mean() * 100,
                    "".join("+" if s > 0 else "-" for s in yr)))
    return pd.DataFrame(out, columns="feature n ic t_ic ls% t_ls top-avg% avg-bot% years".split()).sort_values("t_ic")


if __name__ == "__main__":
    P = load()
    F, age = features(P)
    med = P["qv"].rolling(30, min_periods=15).median()
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    U = (med.rank(axis=1, ascending=False) <= top) & (med >= 2e6) & (age >= 30)
    print("universe", top, "mean size", U[(U.index >= "2020-06-01") & (U.index < END)].sum(axis=1).mean().round(0))
    for h in [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else (1, 3, 7, 14):
        t = run(P, F, U, h, pd.Timestamp("2020-06-01", tz="UTC"), END)
        t.to_csv(D.parent / "out" / f"edge_map_top{top}_h{h}.csv", index=False)
        s = t[t.t_ic.abs() >= 2.5]
        print(f"\nh={h}d, |t_ic|>=2.5: {len(s)} of {len(t)}")
        print(s.round(3).to_string(index=False))
