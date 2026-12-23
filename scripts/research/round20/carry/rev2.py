"""Reverse carry on every coin OKX lends, rolling proof and stresses.
Two ways to hold it: 'two' = coin borrowed and sold on OKX, perp long on Binance, Bybit or Hyperliquid (each leg has its own margin, forced closes count);
'one' = both legs inside one OKX account, so a jump in the coin moves nothing but the gap. OKX perp prices are Binance's or Bybit's (stand-in), funding is OKX's own."""
import itertools
import pickle

import numpy as np
import pandas as pd

import eng as E
import panel
import rev

tb = E.tbill()
pay, known = rev.rates()


def okx():
    f = {}
    for x in sorted((E.D / "okx_fund").glob("*.parquet")):
        if x.stem not in pay:
            continue
        d = pd.read_parquet(x)
        r = pd.Series(pd.to_numeric(d.funding_rate, errors="coerce").to_numpy(), index=pd.to_datetime(d.funding_time, unit="ms", utc=True)).dropna()
        g = E.D / "okx_dec" / x.name
        if g.exists():
            n = pd.read_parquet(g)
            r = pd.concat([r, pd.Series(n.r.to_numpy(float), index=pd.to_datetime(n.t, unit="ms", utc=True))])
        r.index = r.index.round("min")
        f[x.stem] = panel.paid(r[~r.index.duplicated()].sort_index())
    F = pd.DataFrame(f).reindex(E.IDX)
    E._c["okx", "f"] = F
    for k in "ohlcq":
        a, b = E.P("bn", k), E.P("by", k)
        E._c["okx", k] = pd.DataFrame({c: (a[c] if c in a and (c not in b or a[c].notna().sum() >= b[c].notna().sum()) else b[c]).where(F[c].notna()) for c in F if c in a or c in b})


def arrays(venues, extra=1.0):
    B = rev.flip(E.pairs([("spot", v) for v in venues], sqmin=1e6, coins=set(pay.columns)), pay * extra, known * extra)
    if venues == ("okx",):
        B["hit"] = np.zeros_like(B["hit"])
    return B


def sig(B, venues, a):
    if a > 1:
        return rev.sig(B, venues, a)
    f = {v: E.P(v, "f").shift(1) for v in venues}
    return np.stack([-f[S][c].to_numpy() for c, S in zip(B["coin"], B["S"])], 1) - B["known"]


GRID = list(itertools.product((1, 3, 7, 14), (5, 10), (3, 5, 10), (.5,)))
START, END = "2024-07-01", "2026-12-21"


def grid(B, V, **k):
    S = {a: sig(B, V, a) for a in (1, 3, 7, 14)}
    return {g: E.run(B, S[g[0]], tb, START, END, slots=g[1], hold=g[2], leave=g[3], **k) for g in GRID}


def chain(out):
    T, r, pick = pd.Series(tb, E.IDX), [], {}
    for y in (2025, 2026):
        sc = {g: (v[0] - T.reindex(v[0].index))[:f"{y - 1}-12-31"].mean() for g, v in out.items()}
        pick[y] = max(sc, key=sc.get)
        r.append(out[pick[y]][0][str(y)])
    return pd.concat(r), pick


def line(n, x):
    print(f"{n:34s}", list(E.stats(x, tb).values()), list(E.years(x).values()), flush=True)


if __name__ == "__main__":
    okx()
    print("coins lent", pay.shape[1], "okx funding panel", E.P("okx", "f").shape[1], "last", E.P("okx", "f").dropna(how="all").index[-1].date())
    for lab, V in (("two", ("bn", "by", "hl")), ("one", ("okx",))):
        B = arrays(V)
        for a in (1, 3, 14):
            s = sig(B, V, a)
            for lo, hi in ((5e-4, 1e-3), (1e-3, 2e-3), (2e-3, 5e-3), (5e-3, 1)):
                m = B["ok"] & B["live"] & (s > lo) & (s <= hi)
                m[: E.IDX.get_indexer([pd.Timestamp(START, tz="UTC")])[0]] = False
                nx = [np.nanmean(B["gain"][k - 1:][m[: len(m) - k + 1]]) * 1e4 for k in (1, 2, 3, 6, 11)]
                print(lab, a, f"edge {lo*1e4:.0f}-{hi*1e4:.0f}", "n", m.sum(), "days", m.any(1).sum(), "coins", m.any(0).sum(), "gain bps on day 1, 2, 3, 6, 11", np.round(nx, 1).tolist(), flush=True)
        out = grid(B, V)
        for g, v in out.items():
            print("rev2", lab, g, list(E.stats(v[0], tb).values()), list(E.years(v[0]).values()), "dep", round(float(v[1].mean()), 2), "f", v[2])
        x, pick = chain(out)
        print("picks", pick)
        line(lab + " chain", x)
        pickle.dump((x, pick), open(E.D / f"rev_{lab}.pkl", "wb"))
        for n, k in (("2x costs", dict(k=2)), ("one day late", dict(lag=1)), ("a dead leg loses 10%", dict(halt=.1))):
            z = grid(B, V, **k)
            line(f"{lab} {n}, same picks", pd.concat([z[p][0][str(y)] for y, p in pick.items()]))
        for i in range(3):
            line(f"{lab} random pairs {i}", E.run(B, sig(B, V, 3), tb, "2025-01-01", END, slots=10, hold=5, rand=i, gross=.2)[0])
        z = grid(arrays(V, 1.5), V)
        line(f"{lab} borrow 1.5x dearer", pd.concat([z[p][0][str(y)] for y, p in pick.items()]))
