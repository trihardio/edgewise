"""Dated futures against spot (Binance quarterlies). Buy the coin, short the quarterly, hold to the day of delivery.
Coin-margined: the coin itself is the margin, so 1 of capital per 1 of coin and no liquidation. USDT-margined: 1 + 1/3.
Fills at the 00:00 UTC open after a decision on the close before it. Costs: spot 0.10% + 2 bps (alts 5), future 0.05% + 3 bps (alts 8), delivery 0.015%."""
import itertools

import numpy as np
import pandas as pd

import eng as E

tb = pd.Series(E.tbill(), E.IDX)


def expiries():
    q = pd.date_range("2020-09-01", "2027-12-31", freq="QE", tz="UTC")
    return pd.DatetimeIndex([d.normalize() - pd.Timedelta(days=(d.weekday() - 4) % 7) for d in q])


X = expiries()
nxt = pd.Series([X[X > d - pd.Timedelta(days=0) - pd.Timedelta(seconds=1)][0] for d in E.IDX], E.IDX)      # on the day of delivery the 00:00 open still is the old contract


def load(k, c):
    s = pd.DataFrame({"o": E.P("spot", "o")[c], "c": E.P("spot", "c")[c]})
    f = {t: pd.read_parquet(E.D / f"fut_{k}_{c}_{t}.parquet").reindex(E.IDX) for t in ("cq", "nq")}
    f = {t: x.where(x.v > 0) for t, x in f.items()}                               # bars nobody traded in carry made-up prices (USDT-margined next quarter, 2021-22)
    return s, f


def book(k, c, over=0.0, dte=(20, 190), leave=-.02, start="2020-10-01", end="2026-12-21"):
    s, f = load(k, c)
    maj = c in E.MAJ
    side = 1e-3 + 5e-4 + (5e-4 if maj else 1.3e-3)
    cap = 1.0 if k == "cm" else 4 / 3
    price = lambda x, d, p: f["cq" if nxt[d] == x else "nq"][p].get(d, np.nan)
    pos, w, r, use, n = None, 0.0, {}, {}, 0
    for d in E.IDX[(E.IDX >= start) & (E.IDX <= end)]:
        y, nd, g = d - pd.Timedelta(days=1), d + pd.Timedelta(days=1), 0.0
        # decide on yesterday's closes
        best = None
        for t in ("cq", "nq"):
            x = nxt[y] if t == "cq" else X[X > nxt[y]][0]
            left = (x - d).days
            b = f[t].c.get(y, np.nan) / s.c.get(y, np.nan) - 1
            if dte[0] <= left <= dte[1] and np.isfinite(b) and abs(b) < .3:
                a = (b - 2 * side) / left * 365 / cap
                if a > tb[d] * 365 + over and (best is None or a > best[0]):
                    best = (a, x)
        if pos is not None:
            left = (pos - d).days
            b = price(pos, y, "c") / s.c[y] - 1
            if left <= 0 or b / max(left, 1) * 365 < leave:
                g -= w * (side - (5e-4 - 1.5e-4 if left <= 0 else 0))
                pos, w = None, 0.0
        if pos is None and best is not None:
            pos, w, n = best[1], 1 / cap, n + 1
            g -= w * side
        if pos is not None:
            a0, a1, b0, b1 = s.o[d], s.o.get(nd, np.nan), price(pos, d, "o"), price(pos, nd, "o") if nd in nxt.index else np.nan
            m = (a1 - a0 - b1 + b0) / a0
            g += w * (m if np.isfinite(m) else 0) + (0 if k == "cm" else 0)
        else:
            g += tb[d]
        r[d], use[d] = g, w * cap
    return pd.Series(r), pd.Series(use), n


if __name__ == "__main__":
    have = sorted({tuple(p.stem.split("_")[1:3]) for p in E.D.glob("fut_*_cq.parquet") if (E.D / p.name.replace("cq", "nq")).exists()})
    for k, c in have:
        s, f = load(k, c)
        left = {"cq": (pd.DatetimeIndex(nxt) - E.IDX).days, "nq": (pd.DatetimeIndex([X[X > x][0] for x in nxt]) - E.IDX).days}
        z = pd.DataFrame({t: ((f[t].c / s.c - 1) / left[t] * 36500).where(left[t] > 10) for t in f})["2020-08":]
        print(k, c, "basis %/yr by year, current and next quarter", z.groupby(z.index.year).median().round(1).to_dict("list"), flush=True)
        for over, lo, leave in itertools.product((0, .03), (20, 60), (-.02, .02)):
            x, u, n = book(k, c, over, (lo, 190), leave)
            x = x["2021":]
            print("  over", over, "min days", lo, "leave", leave, list(E.stats(x, tb.to_numpy()).values()), list(E.years(x).values()), "used", u.groupby(u.index.year).mean().round(2).tolist(), "trades", n, flush=True)
