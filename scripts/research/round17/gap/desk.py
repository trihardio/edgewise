"""The gap desk on one-minute bars, two venues of the same trade. Import `trades`.

venue "spot":  Binance perp above Binance spot (only that side: no borrowed coin). Long spot, short perp.
venue "bybit": Binance perp against Bybit perp, either side. Short the dear one, long the cheap one.
Signal: a closed minute with the signed gap over x (and, with hold=1, the minute before it too), both legs $5k+ traded in the minute.
Fills, both at entry and exit: o = next minute's open (optimistic: Bybit writes the previous close as the open), c = next minute's CLOSE, a full
minute late (the one the lab judges on), v = mean of that minute's four prices.
Out: first closed minute with the signed gap under y, or T hours. After midnight the exit runs on closed hourly bars (fill at the hour's open).
A funding stamp is booked only when the pair was open before it. P&L in fractions of one leg."""
import sys
import numpy as np
import pandas as pd
from common import H, Panel, SPOT_FEE

MINQ = 5e3


class Hourly:
    def __init__(self, mode):
        P = self.P = Panel(mode, "po pc so sc fr")
        self.col = {s: j for j, s in enumerate(P.syms)}
        bo, bc, bf = (np.full(P.po.shape, np.nan, np.float32) for _ in range(3))
        for j, s in enumerate(P.syms):
            f = H / f"cache/bybit_{mode}/{s}.parquet"
            if not f.exists():
                continue
            d = pd.read_parquet(f, columns=["open", "close"])
            d.index = pd.DatetimeIndex(d.index).as_unit("ns")
            d = d[~d.index.duplicated()].reindex(P.idx)
            bo[:, j], bc[:, j] = d.open, d.close
            r = pd.read_parquet(f.with_name(f"{s}_f.parquet")).rate
            if len(r):
                r.index = pd.DatetimeIndex(r.index).as_unit("ns").round("h")
                bf[:, j] = r.groupby(level=0).sum().reindex(P.idx)
        cA, cB = np.nancumsum(np.nan_to_num(P.fr), 0), np.nancumsum(np.nan_to_num(bf), 0)
        self.B = {"spot": (P.so, P.sc, cA * 0, 2 * (SPOT_FEE + .0005 + 2 * P.slip)), "bybit": (bo, bc, cB, 2 * (.0005 + .00055 + 2 * P.slip))}
        self.cA = cA


def days(mode, venue):
    stem, b = {("design", "spot"): "m1a", ("sealed", "spot"): "m1b"}.get((mode, venue), f"x1_{mode}"), "s" if venue == "spot" else "b"
    for f in sorted((H / "cache").glob(stem + ".part*")):
        d = pd.read_parquet(f)
        n = len(d) // 1440
        A = {k: d["p" + k].to_numpy().reshape(n, 1440) for k in "ohlcq"}
        B = {k: d[b + k].to_numpy().reshape(n, 1440) for k in "ohlcq"}
        t = pd.DatetimeIndex(d.t.to_numpy()[::1440])
        yield d.sym.to_numpy()[::1440], t.tz_localize("UTC") if t.tz is None else t, A, B


def trades(mode, venue, grid, hr):
    """grid: list of (x, y, T hours, hold)."""
    P, (Bo, Bc, cB, cost), out, busy = hr.P, hr.B[venue], [], {}
    for sym, day, A, B in days(mode, venue):
        G = A["c"] / B["c"] - 1
        ok = np.isfinite(G) & (np.abs(G) < .5) & (A["q"] >= MINQ) & (B["q"] >= MINQ)
        can = np.isfinite(A["o"]) & np.isfinite(B["o"])
        va, vb = sum(A[k] for k in "ohlc") / 4, sum(B[k] for k in "ohlc") / 4
        S = np.abs(G) if venue == "bybit" else G
        xm = min(q[0] for q in grid)
        for i in np.flatnonzero((ok & (S > xm)).any(1)):
            j, h0 = hr.col[sym[i]], P.idx.searchsorted(day[i])
            for cell in grid:
                x, y, T, hold = cell
                hit = ok[i] & (S[i] > x)
                if hold:
                    hit[1:] &= hit[:-1].copy() & (np.sign(G[i, 1:]) == np.sign(G[i, :-1]))
                    hit[0] = False
                c, t = np.flatnonzero(hit), 0
                k0 = busy.get((cell, sym[i]))
                if k0 is not None and k0 > day[i]:
                    t = int((k0 - day[i]).total_seconds() // 60)
                while True:
                    c = c[c >= t]
                    if not len(c) or c[0] >= 1438:
                        break
                    t = c[0]
                    if not can[i, t + 1]:
                        t += 1
                        continue
                    s, u = np.sign(G[i, t]), t + 1
                    w = np.flatnonzero((s * G[i, u:1439] < y) & can[i, u + 1:])
                    e, last = (u + w[0] + 1 if len(w) else None), u + T * 60
                    if (e is None or e > last) and last < 1440 and can[i, last:].any():
                        e = last + np.flatnonzero(can[i, last:])[0]
                    elif e is not None and e > last:
                        e = None
                    if e is not None:
                        te = day[i] + pd.Timedelta(minutes=int(e))
                        xa, xb = (A["o"][i, e], va[i, e], A["c"][i, e]), (B["o"][i, e], vb[i, e], B["c"][i, e])
                    else:                                                          # past midnight: hourly closes
                        q, lim = h0 + 24, h0 + int(np.ceil(last / 60))
                        while q < len(P.idx) - 1 and q < lim and not s * (P.pc[q - 1, j] / Bc[q - 1, j] - 1) < y:
                            q += 1
                        while q < len(P.idx) - 1 and q < lim + 168 and not np.isfinite(P.po[q, j] + Bo[q, j]):
                            q += 1
                        q = min(q, len(P.idx) - 1)
                        te, xa, xb = P.idx[q], (P.po[q, j],) * 3, (Bo[q, j],) * 3
                    tu = day[i] + pd.Timedelta(minutes=int(u))
                    a0, a1 = P.idx.searchsorted(tu, side="right") - 1, P.idx.searchsorted(te, side="right") - 1
                    fund = s * ((hr.cA[a1, j] - hr.cA[a0, j]) - (cB[a1, j] - cB[a0, j]))
                    ea, eb = (A["o"][i, u], va[i, u], A["c"][i, u]), (B["o"][i, u], vb[i, u], B["c"][i, u])
                    gn = [s * (xb[k] / eb[k] - xa[k] / ea[k]) for k in range(3)]
                    m = slice(u, (e if e is not None else 1439) + 1)
                    path = s * (B["c"][i, m] / eb[2] - A["c"][i, m] / ea[2])
                    pa = A["h"][i, m] / ea[2] - 1 if s > 0 else 1 - A["l"][i, m] / ea[2]            # move against the Binance leg
                    f = np.isfinite(path)
                    out.append((*cell, sym[i], tu, te, s, G[i, t] * s, (ea[0] / eb[0] - 1) * s, (ea[2] / eb[2] - 1) * s, fund, *gn, cost[j],
                                path[f].min() if f.any() else np.nan, np.nanmax(pa) if np.isfinite(pa).any() else np.nan, min(A["q"][i, u], B["q"][i, u]), P.cls[j]))
                    busy[(cell, sym[i])] = te
                    if e is None or te >= day[i] + pd.Timedelta(days=1):
                        break
                    t = max(e, t + 1)
    return pd.DataFrame(out, columns="x y T hold sym t out side g_close g_o g_c fund gap_o gap_v gap_c cost dip against minq cls".split())


def table(d, keys=("x", "y", "T", "hold"), fills="oc"):
    rows = []
    q0 = np.where(d.t.dt.quarter % 2 == 1, "odd", "even")
    for k, z in d.groupby(list(keys)):
        r = dict(zip(keys, k)) | dict(n=len(z), h=(z.out - z.t).dt.total_seconds().mean() / 3600)
        for f in fills:
            net = (z[f"gap_{f}"] + z.fund - z.cost) * 100
            for q in ("odd", "even"):
                v = net[q0[z.index] == q].dropna()
                r[f"{f}_{q}"], r[f"{f}w_{q}"] = v.mean(), (v > 0).mean() * 100
        r["years_c"] = " ".join(f"{str(a)[2:]}:{v.mean():+.2f}/{len(v)}/{(v > 0).mean()*100:.0f}%" for a, v in net.groupby(z.t.dt.year))
        rows.append(r)
    return pd.DataFrame(rows).round(2)


if __name__ == "__main__":
    mode, venue = sys.argv[1:3]
    assert mode == "design" or (H / "FREEZE.md").exists()
    hr = Hourly(mode)
    grid = [(x, y, T, h) for x in (.01, .015, .02, .03) for y in (0.0,) for T in (1, 4, 24) for h in (0, 1)]
    d = trades(mode, venue, grid, hr)
    d.to_parquet(H / f"cache/desk_{mode}_{venue}.parquet")
    t = table(d)
    t.to_csv(H / f"desk_{mode}_{venue}.csv", index=False)
    print(t.to_string(index=False))
