"""R5 at one minute, full set. Signal: a closed minute with |Binance/Bybit - 1| > x, both legs $5k+ in that minute. Short the dear perp, long the cheap one at the
next minute's open (fill o) or that minute's mean price (fill v). Out: first closed minute with the signed gap under y (next open), else T hours; after
midnight the exit runs on hourly bars. Same coin again only after the exit. Usage: r5x.py design|sealed -> cache/x5_<mode>.parquet, function trades()"""
import sys
import numpy as np
import pandas as pd
from common import H, Panel

SPLIT = lambda t: np.where(t.dt.quarter % 2 == 1, "odd", "even")  # noqa: E731


class Hourly:
    def __init__(self, mode):
        P = self.P = Panel(mode, "po pc fr")
        self.col = {s: j for j, s in enumerate(P.syms)}
        self.bo, self.bc, bf = (np.full(P.po.shape, np.nan, np.float32) for _ in range(3))
        for j, s in enumerate(P.syms):
            f = H / f"cache/bybit_{mode}/{s}.parquet"
            if not f.exists():
                continue
            d = pd.read_parquet(f, columns=["open", "close"])
            d.index = pd.DatetimeIndex(d.index).as_unit("ns")
            d = d[~d.index.duplicated()].reindex(P.idx)
            self.bo[:, j], self.bc[:, j] = d.open, d.close
            r = pd.read_parquet(f.with_name(f"{s}_f.parquet")).rate
            if len(r):
                r.index = pd.DatetimeIndex(r.index).as_unit("ns").round("h")
                bf[:, j] = r.groupby(level=0).sum().reindex(P.idx)
        self.cA, self.cB = np.nancumsum(np.nan_to_num(P.fr), 0), np.nancumsum(np.nan_to_num(bf), 0)
        self.cost = 2 * (.0005 + .00055 + 2 * P.slip)


def days(mode):
    for f in sorted((H / "cache").glob(f"x1_{mode}.part*")):
        d = pd.read_parquet(f)
        n = len(d) // 1440
        A = {k: d[k].to_numpy().reshape(n, 1440) for k in d.columns if k not in ("t", "sym")}
        yield d.sym.to_numpy()[::1440], pd.DatetimeIndex(d.t.to_numpy()[::1440]), A


def trades(mode, grid, hr=None):
    """grid: list of (x, y, T). Returns one frame with the cell in columns x, y, T."""
    hr = hr or Hourly(mode)
    P, out, busy = hr.P, [], {}
    for sym, day, A in days(mode):
        G = A["pc"] / A["bc"] - 1
        ok = np.isfinite(G) & (np.abs(G) < .5) & (A["pq"] >= 5e3) & (A["bq"] >= 5e3)
        can = np.isfinite(A["po"]) & np.isfinite(A["bo"])
        vp, vb = (A["po"] + A["ph"] + A["pl"] + A["pc"]) / 4, (A["bo"] + A["bh"] + A["bl"] + A["bc"]) / 4
        dd = day.tz_localize("UTC") if day.tz is None else day
        for i in np.flatnonzero((ok & (np.abs(G) > min(q[0] for q in grid))).any(1)):
            j, h0 = hr.col[sym[i]], P.idx.searchsorted(dd[i])
            for cell in grid:
                x, y, T = cell
                t = 0
                k0 = busy.get((cell, sym[i]))                                     # still open from the day before
                if k0 is not None and k0 > dd[i]:
                    t = int((k0 - dd[i]).total_seconds() // 60)
                c = np.flatnonzero(ok[i] & (np.abs(G[i]) > x))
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
                    e = u + w[0] + 1 if len(w) else None
                    if e is not None and e - u <= T * 60:
                        pa, pb, te = A["po"][i, e], A["bo"][i, e], dd[i] + pd.Timedelta(minutes=int(e))
                        va, vb2 = vp[i, e], vb[i, e]
                    else:
                        last = u + T * 60                                         # hourly grid from the next hour that is past the minute data or the limit
                        if last < 1439 and can[i, last:1440].any():
                            e = last + np.flatnonzero(can[i, last:1440])[0]
                            pa, pb, te = A["po"][i, e], A["bo"][i, e], dd[i] + pd.Timedelta(minutes=int(e))
                            va, vb2 = vp[i, e], vb[i, e]
                        else:
                            q = h0 + 24
                            lim = h0 + int(np.ceil(last / 60))
                            while q < len(P.idx) - 1 and q < lim and not s * (P.pc[q - 1, j] / hr.bc[q - 1, j] - 1) < y:
                                q += 1
                            while q < len(P.idx) - 1 and q < lim + 168 and not np.isfinite(P.po[q, j] + hr.bo[q, j]):
                                q += 1
                            q = min(q, len(P.idx) - 1)
                            pa, pb, te = P.po[q, j], hr.bo[q, j], P.idx[q]
                            va, vb2 = pa, pb
                    tu = dd[i] + pd.Timedelta(minutes=int(u))
                    a0, a1 = P.idx.searchsorted(tu, side="right") - 1, P.idx.searchsorted(te, side="right") - 1   # stamps strictly after the fill hour's start
                    fund = s * ((hr.cA[a1, j] - hr.cA[a0, j]) - (hr.cB[a1, j] - hr.cB[a0, j]))
                    g1 = s * (pb / A["bo"][i, u] - pa / A["po"][i, u])
                    g2 = s * (vb2 / vb[i, u] - va / vp[i, u])
                    m = slice(u, (e if te < dd[i] + pd.Timedelta(days=1) and e else 1439) + 1)
                    path = s * (A["bc"][i, m] / A["bo"][i, u] - A["pc"][i, m] / A["po"][i, u])
                    dip = np.nanmin(path) if np.isfinite(path).any() else np.nan
                    out.append((*cell, sym[i], tu, te, s, G[i, t] * s, (A["po"][i, u] / A["bo"][i, u] - 1) * s, fund, g1, g2, hr.cost[j], dip, min(A["pq"][i, t], A["bq"][i, t]), P.cls[j]))
                    busy[(cell, sym[i])] = te
                    if te >= dd[i] + pd.Timedelta(days=1):
                        break
                    t = max(e, t + 1)
    return pd.DataFrame(out, columns="x y T sym t out side g_close g_open fund gap_o gap_v cost dip minq cls".split())


if __name__ == "__main__":
    mode = sys.argv[1]
    grid = [(x, y, T) for x in (.0075, .01, .015, .02) for y in (0.0, .002) for T in (1, 4, 24)]
    d = trades(mode, grid)
    d.to_parquet(H / f"cache/x5_{mode}.parquet")
    rows = []
    for k, z in d.groupby(["x", "y", "T"]):
        r = dict(x=k[0] * 100, y=k[1] * 100, T=k[2], n=len(z), hold_h=(z.out - z.t).dt.total_seconds().mean() / 3600)
        for f in ("o", "v"):
            net = (z[f"gap_{f}"] + z.fund - z.cost) * 100
            for q in ("odd", "even"):
                v = net[SPLIT(z.t) == q].dropna()
                r[f"{f}_{q}"], r[f"{f}w_{q}"] = v.mean(), (v > 0).mean() * 100
            if f == "o":
                r["years_o"] = " ".join(f"{a}:{v.mean():+.2f}/{len(v)}/{(v > 0).mean()*100:.0f}%" for a, v in net.groupby(z.t.dt.year))
        rows.append(r)
    t = pd.DataFrame(rows).round(2)
    t.to_csv(H / f"r5x_{mode}.csv", index=False)
    print(t.to_string(index=False))
