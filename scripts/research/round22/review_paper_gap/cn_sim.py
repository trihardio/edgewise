"""Crash Net rebuild, step 2: 384 versions from the fills of cn_build.py. Usage: cn_sim.py [THROUGH] [COSTMULT]"""
import sys, itertools, numpy as np, pandas as pd
from pathlib import Path
from cn_build import D, H, R, L
SETS = ((5,), (7,), (10,), (14,), (5, 10), (7, 14), (5, 7, 10, 14), (7, 10, 14, 20))
GRID = list(itertools.product(SETS, (1, 4, 12, 24), (20, 40, 100), (0, 1), (0, 1)))      # depths, hours, coins, sell at 80% back, six-coin rule
DAYS = pd.date_range("2020-01-01", "2026-12-01", freq="D", tz="UTC"); N = len(DAYS)
class Book:
    def __init__(s, thr=.001, mult=1., touch=.001, slip=0., drop=None):
        M = pd.read_parquet(D / f"cn_ev_{thr}.parquet"); z = np.load(D / f"cn_ev_{thr}.npz"); o = np.lexsort((M.m, M.sym, M.t)); 
        if drop is not None: o = o[~M.t.iloc[o].dt.normalize().isin(drop).to_numpy()]
        s.M = M = M.iloc[o].reset_index(drop=True); s.px, s.hi, s.lo, s.fc = (z[k][o].astype(float) for k in ("px", "hi", "lo", "fc")); n = len(M); s.nan = int(np.isnan(s.px).any(1).sum()); s.px = pd.DataFrame(s.px).bfill(axis=1).ffill(axis=1).to_numpy()   # a missing bar: sold at the next one that printed
        s.day = ((M.t - DAYS[0]).dt.total_seconds() // 86400).astype(int).to_numpy(); s.bar = ((M.t - DAYS[0]).dt.total_seconds() // 900).astype(int).to_numpy(); s.slot = M.groupby(["sym", "m"]).ngroup().to_numpy(); s.symi = M.groupby("sym").ngroup().to_numpy()
        maj = M.sym.isin(["BTCUSDT", "ETHUSDT"]).to_numpy(); mk = (.0005 + np.where(maj, .0002, .001)) * mult + slip; s.mk_cost = mk; rest = .0002 * mult
        F = M.fill.to_numpy(); tgt = M.lim.to_numpy() + .8 * (M.ref - M.lim).to_numpy(); s.n = n; s.F = F; r = np.arange(n)
        up = s.hi >= (tgt * (1 + touch))[:, None]; up[:, 0] = False                       # never sold in the bar that bought
        s.first = np.where(up.any(1), up.argmax(1), 10**6); mid = 96 - s.bar % 96; s.mid = mid       # bars from the fill bar to the next 00:00
        def out(x, p, cost):                                                               # (exit offset, profit on the entry day, on the next day)
            f = np.where(x > 0, s.fc[r, np.minimum(x, L - 1)], 0); tot = p / F - 1 - f - rest - cost * p / F
            q = s.px[r, np.minimum(mid, L - 1)] / F - 1 - s.fc[r, np.minimum(mid, L - 1)] - rest; late = x > mid
            return x, np.where(late, q, tot), np.where(late, tot - q, 0), tot
        s.o = {}
        for h in (1, 4, 12, 24):
            x = np.full(n, 1 + 4 * h); s.o[h, 0] = out(x, s.px[r, x], mk); hit = s.first < x                       # market: open of the bar after the last held one
            y = np.where(hit, s.first, x); s.o[h, 1] = out(y, np.where(hit, np.maximum(tgt, s.px[r, np.minimum(y, L - 1)]), s.px[r, x]), np.where(hit, rest, mk))
        s.next = out(np.ones(n, int), s.px[:, 1], mk); s.rk = M.rk.to_numpy(); s.m = M.m.to_numpy()
    def run(s, g, trades=False):
        ms, h, k, tg, six = g; e = np.flatnonzero((s.rk <= k) & np.isin(s.m, ms)); x, a, b, tot = (v[e] for v in s.o[h, tg])
        if six:
            u = pd.DataFrame({"t": s.bar[e], "c": s.symi[e]}).drop_duplicates().groupby("t").size(); few = u.reindex(s.bar[e]).to_numpy() < 6
            nx = [v[e] for v in s.next]; x, a, b, tot = (np.where(few, p, q) for p, q in zip(nx, (x, a, b, tot)))
        busy = {}; keep = np.zeros(len(e), bool)
        for i, (sl, t, xx) in enumerate(zip(s.slot[e].tolist(), s.bar[e].tolist(), x.tolist())):
            if busy.get(sl, -1) <= t: keep[i] = True; busy[sl] = t + xx
        e, x, a, b, tot = e[keep], x[keep], a[keep], b[keep], tot[keep]; w = 1 / (k * len(ms)); out = np.bincount(s.day[e], a, N + 2) + np.bincount(s.day[e] + 1, b, N + 2)
        y = pd.Series(w * out[:N], DAYS); return (y, pd.DataFrame({"e": e, "x": x, "r": tot, "w": w})) if trades else y
def stat(x, a="2021"):
    x = x[a:"2026-11-30"]; q = (1 + x).cumprod(); y = len(x) / 365.25; return dict(cagr=round(100 * float(q.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(float(x.mean() / x.std() * 365.25 ** .5), 2), dd=round(100 * float((1 - q / q.cummax().clip(lower=1)).max()), 1))
yrs = lambda x: {int(y): round(100 * float((1 + z).prod() - 1), 1) for y, z in x["2021":"2026-11-30"].groupby(x["2021":"2026-11-30"].index.year)}
TWELVE = [((5, 7, 10, 14), h, k, 1, 0) for h in (1, 4, 12, 24) for k in (20, 40, 100)]
if __name__ == "__main__":
    B = Book(float(sys.argv[1]) if len(sys.argv) > 1 else .001, float(sys.argv[2]) if len(sys.argv) > 2 else 1.); X = pd.DataFrame({str(g): B.run(g) for g in GRID})
    a = X.mean(axis=1); t = X[[str(g) for g in TWELVE]].mean(axis=1); print("fills with a missing bar in the next 24 hours", B.nan, "| empty days", int(X.isna().any(axis=1).sum())); print("384:", stat(a), yrs(a)); print("12:", stat(t), yrs(t)); print("versions with a profit", int(((1 + X["2021":]).prod() > 1).sum()), "of", X.shape[1])
    if len(sys.argv) < 2:
        X.to_parquet(D / "cn_versions.parquet"); a["2021":"2026-11-30"].rename("ret").rename_axis("date").to_csv(H / "returns_crash_net_all384_own.csv")
        l = pd.read_csv(R / "round22/paper_gap/returns_crash_net_average.csv", parse_dates=["date"]).set_index("date").ret; l.index = l.index if l.index.tz else l.index.tz_localize("UTC")
        print("lab file", len(l), str(l.index[0])[:10], str(l.index[-1])[:10], stat(l), yrs(l)); z = pd.concat([a, l], axis=1).dropna(); print("daily correlation", round(z.corr().iloc[0, 1], 3))
