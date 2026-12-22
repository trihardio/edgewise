"""Shock Snapback: after a BTC-led shock buy the 20 most traded alts and short BTC, equal value, 24h. snap2.py design | sealed
Entry: open of the hour after the event hour closed. Costs a side: alts 0.05% + 0.10%, BTC 0.05% + 0.02%, slippage doubled on entry. Funding: daily stamps / 24.
R = pair return / stop distance; stop on the pair at an hourly close beyond it, filled at the next hourly open with doubled slippage."""
import sys
import numpy as np
import pandas as pd
import events as V
H = V.H; mode = sys.argv[1]
VERS = {"VOL- 24h": (["VOL-"], 24, 20, 0), "DOM+ 24h": (["DOM+"], 24, 20, 0), "CASC- 24h": (["CASC-"], 24, 20, 0), "union 24h": (["VOL-", "DOM+", "CASC-"], 24, 20, 0), "union 48h": (["VOL-", "DOM+", "CASC-"], 48, 20, 0),
        "union 24h stop 4%": (["VOL-", "DOM+", "CASC-"], 24, 20, .04), "union 24h top 40": (["VOL-", "DOM+", "CASC-"], 24, 40, 0), "union 24h alts only": (["VOL-", "DOM+", "CASC-"], 24, 20, 0)}


def run(M, O, rk, fd, evs, hold, N, stop, k=1.0, hedge=True):
    out, free = [], -1
    for i in evs:
        a = i + 1
        if a < free or a + hold >= M.n: continue
        js = np.flatnonzero((rk[i] <= N) & np.isfinite(O[a])); js = js[js != M.btc]
        if len(js) < 10: continue
        end, path, x2 = a + hold, None, 1
        A = np.nanmean(np.where(np.isfinite(O[a:end + 1][:, js]), O[a:end + 1][:, js], np.nan) / O[a, js], axis=1) - 1
        B = (O[a:end + 1, M.btc] / O[a, M.btc] - 1) * hedge; p = A - B
        if stop:
            z = np.flatnonzero(p[1:-1] <= -stop)
            if len(z): end = a + z[0] + 2; x2 = 2
        n = end - a
        f = (np.nanmean(fd[a:end][:, js], axis=1).sum() - hedge * fd[a:end, M.btc].sum()) / 24
        c = k * ((5e-4 + 2e-3) + (5e-4 + 1e-3 * x2) + hedge * ((5e-4 + 4e-4) + (5e-4 + 2e-4 * x2)))
        out.append((M.idx[a], p[n] - f - c, p[n], p[: n + 1].min(), n)); free = end
    return pd.DataFrame(out, columns="t net gross low hours".split())


def load(mode):
    M = V.Mkt(mode); rk = pd.DataFrame(np.where(M.top, M.med, np.nan)).rank(axis=1, ascending=False).to_numpy()
    O = pd.DataFrame(M.o).ffill(limit=6).to_numpy()
    f = pd.read_parquet(H.parents[1] / "round17/data/fund_pnl.parquet"); d = M.idx[::24]
    return M, O, rk, np.repeat(np.nan_to_num(f.reindex(index=d, columns=M.cols).to_numpy(float)), 24, 0)


if __name__ == "__main__":
    M, O, rk, fd = load(mode); E = V.market(M); rng = np.random.default_rng(12); rows = []
    lo = M.idx.searchsorted(pd.Timestamp("2020-09-01" if mode == "design" else "2024-01-01", tz="UTC")); yrs = (M.n - lo) / 8766
    names = list(VERS) if mode == "design" else [x.strip() for x in open(H / "FROZEN_SNAP.txt")]
    for nm in names:
        es, hold, N, st = VERS[nm]; hg = "alts only" not in nm
        b = np.zeros(M.n, bool)
        for e in es: b[E[e]] = True
        ev = np.flatnonzero(b); ev = ev[ev >= lo]
        T = run(M, O, rk, fd, ev, hold, N, st, hedge=hg); T2 = run(M, O, rk, fd, ev, hold, N, st, 2.0, hg)
        L = M.n - lo - hold - 2; R = np.array([run(M, O, rk, fd, np.sort(lo + (ev - lo + s) % L), hold, N, st, hedge=hg).net.mean() for s in rng.integers(48, L - 48, 100)])
        v = T.net * 100; q = T.t.dt.quarter % 2 == 1; eq = v.cumsum(); ds = st * 100 or v.std() * 1.5
        rows.append(dict(version=nm, n=len(v), a_year=len(v) / yrs, net=v.mean(), gross=T.gross.mean() * 100, net2x=T2.net.mean() * 100, t=v.mean() / v.std() * len(v) ** .5, win=(v > 0).mean() * 100, PF=v[v > 0].sum() / -v[v < 0].sum(), worst=v.min(), dd_sum=(eq.cummax() - eq).max(),
                         rand_p95=np.percentile(R, 95) * 100, no_best10=v.drop(v.nlargest(10).index).mean(), odd=v[q].mean(), even=v[~q].mean(), **{str(y): v[T.t.dt.year == y].mean() for y in sorted(T.t.dt.year.unique())}))
        T.to_csv(H / f"cache/snap_{mode}_{nm.replace(' ', '_').replace('%', '')}.csv", index=False)
    o = pd.DataFrame(rows); o.to_csv(H / f"out/snap2_{mode}.csv", index=False); print(o.iloc[:, :12].round(2).to_string(index=False)); print(o[["version"] + list(o.columns[12:])].round(2).to_string(index=False))
