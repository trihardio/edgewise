"""Routes 2a, 2b, 6: buy the coin, short its dated future, hold until delivery (gap must close) or until the gap has already gone.

cm = the coin itself is the margin of a coin-margined short of the same dollar size (1x, no liquidation): worth F0 * S(t) / F(t).
um = spot + USDT-margined short at 3x: capital 4/3 of the notional. Marks and trades at 00:00 UTC opens, delivery at 08:00.
Costs: spot 0.10% a side, futures 0.05% in and 0.05% at delivery, slippage a leg traded (2 bps BTC ETH, 10 bps the rest). Load is cut at `end`."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SPOT = HERE.parents[3] / "data/cache/binance_vision/spot_1h"
U = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731
SLIP = lambda c: 2e-4 if c in ("BTC", "ETH") else 10e-4  # noqa: E731


def load(end, kinds=("cm", "um")):
    """One frame a contract: daily 00:00 rows plus the delivery row; f, s, dte, qv (24h USD volume), ok (traded in that hour)."""
    out, spot = {}, {}
    for mk in kinds:
        for f in sorted((HERE / f"data/dated_{mk}").glob("*.parquet")):
            m = re.match(r"([A-Z0-9]+?)USDT?_(\d{6})$", f.stem)
            coin, exp = m[1], pd.to_datetime(m[2], format="%y%m%d").tz_localize("UTC") + pd.Timedelta(hours=8)
            if exp >= end or not (SPOT / f"{coin}USDT.parquet").exists():           # contracts that deliver after the seal are not opened at all
                continue
            if coin not in spot:
                spot[coin] = pd.read_parquet(SPOT / f"{coin}USDT.parquet", columns=["open", "close"]).loc[: end - pd.Timedelta(hours=1)]
            d = pd.read_parquet(f)
            d = d[d.index < exp]
            usd = (d.quote_volume * d.close if mk == "cm" else d.quote_volume).rolling(24, min_periods=1).sum().shift(1)
            x = pd.DataFrame(dict(f=d.open, qv=usd, ok=d.volume > 0)).join(spot[coin].open.rename("s"))
            x = x[x.index.hour == 0]
            s = spot[coin].close.reindex([exp - pd.Timedelta(hours=1)]).iloc[0]
            x.loc[exp] = [s, np.nan, False, s]                                     # delivery: future = spot
            x["dte"] = (exp - x.index).total_seconds() / 86400
            out[mk, coin, exp] = x.dropna(subset=["f", "s"]).astype(dict(f=float, s=float, ok=bool))
    return out


def cost(mk, coin):
    """(in, out at delivery): spot and future bought in; spot sold and the delivery fee."""
    s = SLIP(coin)
    return 1e-3 + s + 5e-4 + s, 1e-3 + s + 5e-4


def value(mk, x, i):
    """Profit path per 1 of notional from row i, before costs."""
    f, s = x.f.to_numpy(), x.s.to_numpy()
    return f[i] * s[i:] / f[i:] / s[i] - 1 if mk == "cm" else s[i:] / s[i] - f[i:] / f[i]


def trades(C, h, early, coins=None, min_qv=2e6, lo_dte=7, k=1.0):
    """At most one contract a coin and margin kind; the richest net annual yield to delivery first."""
    out = []
    for mk, coin in sorted({q[:2] for q in C}):
        if coins and coin not in coins:
            continue
        cs = {q[2]: x for q, x in C.items() if q[:2] == (mk, coin)}
        ci, co = (k * q for q in cost(mk, coin))
        c = ci + co
        y = pd.DataFrame({e: ((x.f / x.s - 1 - c) * 365 / x.dte).where((x.qv >= min_qv) & x.ok & (x.dte >= lo_dte)) for e, x in cs.items()})
        t, days = y.index.min(), y.index
        while t is not None and t in days:
            r = y.loc[t]
            if r.max() > h:
                e = r.idxmax()
                x = cs[e]
                i = x.index.get_loc(t)
                v = value(mk, x, i)
                u = len(v) - 1
                if early:                                                           # the gap has closed before its date: take it
                    gone = np.flatnonzero((x.f.to_numpy()[i + 1:] <= x.s.to_numpy()[i + 1:]) & x.ok.to_numpy()[i + 1:])
                    u = gone[0] + 1 if len(gone) else u
                n = v[: u + 1].copy()
                n[1:] -= ci
                n[-1] -= co + (0 if u == len(v) - 1 else k * SLIP(coin))             # an early close also pays slippage on the future
                out.append(dict(t=t, out=x.index[i + u], mk=mk, coin=coin, exp=e, gap=x.f.iloc[i] / x.s.iloc[i] - 1, net=n[-1], days=(x.index[i + u] - t).total_seconds() / 86400,
                                path=pd.Series(n, x.index[i:i + u + 1])))
                nx = days[days > x.index[i + u]]
            else:
                nx = days[days > t]
            t = nx[0] if len(nx) else None
    return pd.DataFrame(out)


def book(tr, a, b, slots, cap):
    """Daily marked-to-market profit in % of the full capital; `cap` = capital per 1 of notional."""
    idx = pd.date_range(a, b, freq="D", inclusive="left")
    p, n = pd.Series(0.0, idx), pd.Series(0, idx)
    for q in tr.sort_values(["t", "gap"], ascending=[True, False]).itertuples():
        if q.t < a or q.t >= b or n.get(q.t, 0) >= slots:
            continue
        d = pd.Series(np.diff(q.path.to_numpy()), q.path.index[:-1])                 # a day's profit runs from its 00:00 to the next mark
        d = d[d.index < b]
        p = p.add(d / slots / cap, fill_value=0)
        n.loc[q.path.index[0]: q.path.index[-2]] += 1
    return p.reindex(idx).fillna(0), n


def show(tr, a, b, slots, cap):
    x = tr[(tr.t >= a) & (tr.t < b)]
    p, n = book(tr, a, b, slots, cap)
    on = p[n > 0]
    yrs = (b - a).days / 365.25
    eq = p.cumsum()
    w = x.net > 0
    aw, al = x.net[w].mean(), -x.net[~w].mean() if (~w).any() else 0
    wk = on.resample("W").sum()
    wk = wk[n.resample("W").max() > 0]
    return dict(n=len(x), n_yr=len(x) / yrs, green=(on > 0).mean() * 100, weeks=(wk > 0).mean() * 100, worst_day=p.min() * 100, win=w.mean() * 100, need=100 * al / (aw + al) if al else 0,
                net=x.net.mean() * 100, hold=x.days.mean(), yr=p.sum() / yrs * 100, dd=(eq.cummax() - eq).max() * 100, busy=(n > 0).mean() * 100, used=n.mean() / slots * 100)


if __name__ == "__main__":
    C = load(U("2024-01-01"))
    print(len(C), "contracts", {m: sum(q[0] == m for q in C) for m in ("cm", "um")})
    rows = []                                                                       # the map: gap by year and days to delivery
    for (mk, coin, e), x in C.items():
        y = x[(x.dte > 7) & x.ok & (x.qv >= 2e6)]
        rows.append(pd.DataFrame(dict(mk=mk, big=coin in ("BTC", "ETH"), yr=y.index.year, far=y.dte > 60, ann=(y.f / y.s - 1) * 365 / y.dte * 100, left=(y.f / y.s - 1 - sum(cost(mk, coin))) * 365 / y.dte * 100)))
    m = pd.concat(rows)
    print(m.groupby(["mk", "big", "yr", "far"]).agg(days=("ann", "size"), gap_yr=("ann", "median"), net_yr=("left", "median"), over10=("left", lambda v: (v > 10).mean() * 100)).round(1).to_string())
    print()
    A, B = U("2020-08-01"), U("2024-01-01")
    out = []
    for mk, cap, sets in (("cm", 1.0, (("BTC", "ETH"), None)), ("um", 4 / 3, (("BTC", "ETH"),))):
        K = {q: x for q, x in C.items() if q[0] == mk}
        for coins in sets if K else ():
            for h in (.03, .05, .10, .15):
                for early in (False, True):
                    tr = trades(K, h, early, coins)
                    sl = 2 if coins else 4
                    o = tr[tr.t.dt.quarter % 2 == 1]
                    r = show(tr, A, B, sl, cap)
                    r2 = show(trades(K, h, early, coins, k=2.0), A, B, sl, cap)
                    p, n = book(tr, A, B, sl, cap)
                    q = p.index.quarter % 2 == 1
                    out.append(dict(route="2b" if mk == "cm" else "2a", coins="BTC ETH" if coins else "all", h=h, early=early, **r, yr_odd=p[q].sum() / q.sum() * 36525, yr_even=p[~q].sum() / (~q).sum() * 36525, yr2x=r2["yr"],
                                    by_year=" ".join(f"{v * 100:.1f}" for v in p.groupby(p.index.year).sum())))
    t = pd.DataFrame(out)
    t.to_csv(HERE / "dated_design.csv", index=False)
    print(t.drop(columns=["busy", "n"]).round(1).to_string(index=False))
