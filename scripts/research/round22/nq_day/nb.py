"""Noise-band momentum (Zarattini, Aziz, Barbon) on the 5-minute grid, vectorised over sessions.

path(g, ...) gives the position held after each five-minute check of the regular session; pnl() turns any such path into
gross and cost returns a day, on the notional at 09:30. A decision at the close of bar j fills at the open of bar j+1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from lib import B0, G
from roll import factor

N = 78


class P:
    """What every rule needs of one market: open, prior close (contract change removed), closes, VWAP, noise."""

    def __init__(self, g: G, lookback=14):
        self.g = g
        self.days = g.days
        self.O = g.open[:, B0]
        last = pd.DataFrame(g.close).ffill(axis=1).iloc[:, -1].to_numpy()
        first = pd.DataFrame(g.open).bfill(axis=1).iloc[:, 0].to_numpy()
        self.x = pd.DataFrame(g.close[:, B0:B0 + N]).ffill(axis=1).to_numpy()
        c16 = self.x[:, -1]
        Cp = np.r_[np.nan, c16[:-1]]
        self.roll = factor(g.tag, g.days, np.r_[0, first[1:] / last[:-1] - 1])     # only the contract gap, real gaps stay
        self.Cp = Cp * self.roll
        self.fill = pd.DataFrame(g.open[:, B0:B0 + N + 1])            # open of bar j; the 16:00 open is the exit
        self.fill[N] = self.fill[N].fillna(pd.Series(c16))
        self.fill = self.fill.bfill(axis=1).to_numpy()
        self.hi, self.lo = g.high[:, B0:B0 + N], g.low[:, B0:B0 + N]
        with np.errstate(all="ignore"):
            self.vw = np.nancumsum(g.pv[:, B0:B0 + N], 1) / np.nancumsum(g.volume[:, B0:B0 + N], 1)
        self.mv = np.abs(self.x / self.O[:, None] - 1)
        self.sig = self.noise(lookback)
        self.gap = self.O / self.Cp - 1

    def noise(self, lb):
        return pd.DataFrame(self.mv).rolling(lb, min_periods=min(10, lb)).mean().shift(1).to_numpy()


def path(p: P, mult=1.0, step=6, offset=0, first=30, last_entry=330, exit="both", sig=None, side=0, gapadj=True):
    """offset in bars. Checks when (minutes since open) = first + offset*5 + k*step*5, up to minute 385."""
    s = p.sig if sig is None else sig
    ref_u = np.fmax(p.O, p.Cp) if gapadj else p.O
    ref_l = np.fmin(p.O, p.Cp) if gapadj else p.O
    ub, lb = ref_u[:, None] * (1 + mult * s), ref_l[:, None] * (1 - mult * s)
    ok = ~np.isnan(s) & ~np.isnan(ub)
    pos = np.zeros(len(p.O))
    out = np.zeros((len(p.O), N))
    j0 = first // 5 - 1 + offset
    for j in range(N):
        if j >= j0 and (j - j0) % step == 0 and j < N - 1:
            x, u, l, v = p.x[:, j], ub[:, j], lb[:, j], p.vw[:, j]
            if exit == "both":
                eu, el = np.fmax(u, v), np.fmin(l, v)
            elif exit == "vwap":
                eu, el = v, v
            elif exit == "band":
                eu, el = u, l
            elif exit == "open":
                eu, el = p.O, p.O
            else:                      # hold to the close unless the other band breaks
                eu, el = l, u
            new = np.where((pos > 0) & (x < eu), 0, np.where((pos < 0) & (x > el), 0, pos))
            if (j + 1) * 5 <= last_entry:
                sg = np.where(x > u, 1, np.where(x < l, -1, 0))
                if side:
                    sg = np.where(sg == side, sg, 0)
                new = np.where(new == 0, sg, new)
            pos = np.where(ok[:, j], new, pos)
        out[:, j] = pos
    out[:, N - 1] = 0
    return out


def pnl(p: P, pos: np.ndarray, w=None):
    """gross and cost return a day for a position path (fractions allowed), filled at the next bar's open."""
    d = np.diff(p.fill, axis=1)                                 # move from open j to open j+1, j = 0..77
    gross = np.nansum(pos[:, :-1] * d[:, 1:], 1) / p.O          # position after check j earns from open j+1
    turn = np.abs(np.diff(np.c_[np.zeros(len(pos)), pos], axis=1)).sum(1)
    cost = turn * p.g.cost / p.O
    if w is not None:
        gross, cost = gross * w, cost * w
    return pd.Series(gross, p.days), pd.Series(cost, p.days)


def sh(r):
    return r.mean() / r.std() * 252 ** .5 if r.std() > 0 else 0.0


if __name__ == "__main__":
    # reproduce round 16's I1g3 (expiry weeks included here) and check the fills by hand on one day
    for t in ("NQ", "ES"):
        g = G(t)
        p = P(g)
        pos = path(p)
        gr, c = pnl(p, pos)
        r = gr - c
        ref = pd.read_csv(f"../../round16/w1_nq/ref_I1g3_{t}.csv")
        ref["day"] = pd.DatetimeIndex(pd.to_datetime(ref.entry_t)).tz_convert("America/New_York").tz_localize(None).normalize()
        k = (ref.r * ref.risk / ref.entry).groupby(ref.day).sum()
        mine = r[r.index.isin(k.index)]
        print(t, "days in both", len(mine), "corr", round(np.corrcoef(mine, k.reindex(mine.index))[0, 1], 4),
              "their mean bp", round(k.mean() * 1e4, 2), "mine", round(mine.mean() * 1e4, 2))
        for a, b in (("2017", "2022"), ("2023", "2026")):
            print("  ", a, b, "sharpe gross", round(sh(gr[a:b]), 2), "net", round(sh(r[a:b]), 2))
