"""Reverse carry: short the borrowed coin (OKX margin), long the perp, when longs are paid. Borrow cost = OKX public lending rate / 0.85, floating daily.
Coins: those with OKX lending history in data/borrow. A day with no rate seen in the last 8 days cannot open. Usage: rev.py"""
import sys

import numpy as np
import pandas as pd

import eng as E

tb = E.tbill()


def rates():
    r = {f.stem: pd.read_parquet(f).lend.resample("D").mean() for f in (E.D / "borrow").glob("*.parquet")}
    r = pd.DataFrame(r).reindex(E.IDX).astype(float)
    pay = r.interpolate(limit=8, limit_area="inside").ffill(limit=8) / .85 / 365        # what the day costs
    return pay, (r.ffill(limit=8).rolling(3, min_periods=1).mean() / .85 / 365).shift(1)  # what was known the evening before


def flip(A, pay, known):
    """A spot>perp array turned round: short spot, long perp, borrow paid."""
    p, k = (np.stack([x[c].to_numpy() for c in A["coin"]], 1).astype(np.float32) for x in (pay, known))
    B = dict(A)
    B["gain"] = -A["gain"] - np.nan_to_num(p, nan=np.nanmax(p) if np.isnan(p).all() else .003)
    B["fund"] = -A["fund"] - p
    n = A["gain"].shape[1]
    B["L"] = np.array(["okb"] * n)
    B["cap"] = np.full(n, 2 * A["rho"])
    up = np.stack([(E.P("spot", "h")[c] / E.P("spot", "o")[c] - 1).to_numpy() for c in A["coin"]], 1)
    dn = np.stack([(1 - E.P(s, "l")[c] / E.P(s, "o")[c]).to_numpy() for c, s in zip(A["coin"], A["S"])], 1)
    B["up"], B["down"] = np.nan_to_num(up).astype(np.float32), np.nan_to_num(dn).astype(np.float32)
    B["hit"] = np.maximum(B["up"], B["down"]) > .9 * A["rho"]
    B["ok"] = A["ok"] & np.isfinite(k)
    B["known"] = k
    return B


def sig(B, venues, a):
    s = E.simple(venues, a)
    o = np.stack([-s[S][c].to_numpy() for c, S in zip(B["coin"], B["S"])], 1)
    # shorts are paid when funding is negative: both the short and the long mean must be, so take the weaker of the two
    f = {v: E.P(v, "f") for v in venues}
    w = np.stack([-np.maximum(f[S][c].rolling(3, min_periods=3).mean(), f[S][c].rolling(a, min_periods=int(a * .8)).mean()).shift(1).to_numpy()
                  for c, S in zip(B["coin"], B["S"])], 1)
    return np.minimum(o, w) - B["known"]


if __name__ == "__main__":
    pay, known = rates()
    V = ("bn", "by", "hl")
    print("coins", pay.shape[1], "coin-days with a rate", int(known.notna().sum().sum()), "from", known.dropna(how="all").index[0].date())
    A = E.pairs([("spot", v) for v in V], sqmin=1e6, coins=set(pay.columns))
    B = flip(A, pay, known)
    # raw map first: what a day earns after entry, by predicted edge
    for a in (3, 7, 14):
        s = sig(B, V, a)
        for lo, hi in ((0, 5e-4), (5e-4, 1e-3), (1e-3, 2e-3), (2e-3, 5e-3), (5e-3, 1)):
            m = B["ok"] & B["live"] & (s > lo) & (s <= hi)
            g = B["gain"][m]
            print(a, f"edge {lo*1e4:.0f}-{hi*1e4:.0f} bps/day n {m.sum()} days {m.any(1).sum()} next-day gain {np.nanmean(g)*1e4:.1f} funding less borrow {np.nanmean(B['fund'][m])*1e4:.1f}")
    for a in (3, 7, 14):
        for sl in (5, 10):
            for h in (5, 10, 20):
                E.show(f"rev s{a}", B, sig(B, V, a), tb, "2024-07-01", "2026-12-21", slots=sl, hold=h, leave=.5)
