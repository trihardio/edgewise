"""Route 2c: dated future against the perp of the same coin and margin. Fixed (the gap to delivery) against floating (funding).

d = annual gap of the future over the perp minus trailing annual funding. d > h: short the future, long the perp (earn fixed, pay
floating). d < -h: the reverse. Leave at |d| crossing zero or at delivery. Both legs on margin at 3x: capital 2/3 of the notional."""
import sys

import numpy as np
import pandas as pd

from dated import HERE, SLIP, U, book, load, show

P2 = HERE.parents[1] / "round16/p2_data"


def perp(mk, coin, end):
    k, f = ((P2 / f"binance/1h/{coin}USDT.parquet", P2 / f"binance/funding/{coin}USDT.parquet") if mk == "um" else
            (HERE / f"data/cm_perp_1h/{coin}USD_PERP.parquet", HERE / f"data/cm_perp_fund/{coin}USD_PERP.parquet"))
    if not k.exists() or not f.exists():
        return None
    o = pd.read_parquet(k, columns=["open"]).open
    f = pd.read_parquet(f).rate
    return o[o.index < end], f[f.index < end]


def trades(C, end, mk, N, h, coins=None, stop0=True, min_qv=2e6, k=1.0, lo_dte=7):
    out = []
    for coin in sorted({q[1] for q in C if q[0] == mk}):
        pf = perp(mk, coin, end)
        if pf is None or coins and coin not in coins:
            continue
        o, f = pf
        day = f.groupby((f.index - pd.Timedelta(minutes=30)).floor("D")).sum()
        tr = day.rolling(N, min_periods=N).mean().shift(1) * 365
        cum = f.cumsum()
        side = 1e-3 + 2 * SLIP(coin)
        X = {}
        for q, x in C.items():
            if q[:2] == (mk, coin):
                y = x[["f", "qv", "ok", "dte"]].copy()
                y["p"] = o.reindex(y.index)
                y["c"] = cum.reindex(y.index + pd.Timedelta(minutes=1), method="ffill").to_numpy()   # stamps paid up to and including this minute
                y["d"] = (y.f / y.p - 1) * 365 / y.dte.where(y.dte > 0) - tr.reindex(y.index)
                X[q[2]] = y
        days = sorted({t for y in X.values() for t in y.index if t.hour == 0})
        t0 = None
        for t in days:
            if t0 is not None and t < t0:
                continue
            c = [(abs(y.d[t]) - k * 2 * side * 365 / y.dte[t], e) for e, y in X.items() if t in y.index and y.dte[t] >= lo_dte and y.ok[t] and y.qv[t] >= min_qv and np.isfinite(y.d[t])]
            if not c or max(c)[0] <= h:
                continue
            e = max(c)[1]
            y = X[e].loc[t:].dropna(subset=["p"])
            s = np.sign(y.d.iloc[0])                                                 # +1: short the future, long the perp
            v = s * ((y.p / y.p.iloc[0] - y.f / y.f.iloc[0]) - (y.c - y.c.iloc[0]))
            u = len(v) - 1
            if stop0:
                z = np.flatnonzero((s * y.d.to_numpy()[1:] < 0) & y.ok.to_numpy()[1:])
                u = z[0] + 1 if len(z) else u
            if u < 1:
                continue
            n = v.iloc[: u + 1].to_numpy().copy()
            n[1:] -= k * side
            n[-1] -= k * side
            out.append(dict(t=t, out=y.index[u], mk=mk, coin=coin, exp=e, side=s, gap=abs(y.d.iloc[0]), net=n[-1], days=(y.index[u] - t).total_seconds() / 86400, path=pd.Series(n, y.index[: u + 1])))
            t0 = y.index[u] if y.index[u].hour == 0 else y.index[u].ceil("D")
    return pd.DataFrame(out)


if __name__ == "__main__":
    end = U("2024-01-01")
    C = load(end)
    A, rows = U("2020-10-01"), []
    for mk, coins in (("um", ("BTC", "ETH")), ("cm", ("BTC", "ETH")), ("cm", None)):
        for N in (7, 30):
            for h in (.03, .08):
                tr = trades(C, end, mk, N, h, coins)
                if len(tr) < 5:
                    continue
                sl = 2 if coins else 4
                p, n = book(tr, A, end, sl, 2 / 3)
                q = p.index.quarter % 2 == 1
                rows.append(dict(mk=mk, coins=len(coins or "x" * 10), N=N, h=h, **show(tr, A, end, sl, 2 / 3), odd=p[q].sum() / q.sum() * 36525, even=p[~q].sum() / (~q).sum() * 36525, short_share=(tr.side > 0).mean(),
                                 yr2x=show(trades(C, end, mk, N, h, coins, k=2.0), A, end, sl, 2 / 3)["yr"], by_year=" ".join(f"{v * 100:.1f}" for v in p.groupby(p.index.year).sum())))
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "swap_design.csv", index=False)
    print(t.drop(columns=["n", "busy"]).round(1).to_string(index=False))
