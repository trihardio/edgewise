"""Crash Net attacks: costs, fills, days, years, exposure, marks at the lows, what is won inside the bar that fills."""
import warnings; warnings.filterwarnings("ignore")
import sys, os, numpy as np, pandas as pd
from cn_sim import *
def show(n, x, a="2021"): print(f"{n:36s} {stat(x, a)} {yrs(x)}")
def both(B, n, full=True):
    X = pd.DataFrame({str(g): B.run(g) for g in (GRID if full else TWELVE)}); a = X.mean(axis=1); show(("384 " if full else "12  ") + n, a); return a
B = Book(); T12 = [B.run(g, True) for g in TWELVE]; x12 = sum(y for y, _ in T12) / 12; X = pd.DataFrame({str(g): B.run(g) for g in GRID}); print("fills with a missing bar", B.nan); a = X.mean(axis=1); show("384 base", a); show("12  base", x12)
q = (1 + X["2021":]).cumprod().mean(axis=1); show("384 pots never evened out", q.pct_change().fillna(q.iloc[0] - 1))
show("384 without 2021", a["2022":], "2022"); show("384, 2025-26 only", a["2025":], "2025")
for d in ("2021-05-19", "2025-10-10"): show(f"384 without {d}", a.drop(pd.Timestamp(d, tz="UTC")))
s = a["2021":"2026-11-30"].sort_values(ascending=False); show("384 without its best 20 days", a.drop(s.index[:20])); print("best days", {str(k.date()): round(100 * v, 1) for k, v in s.head(8).items()}, "worst", {str(k.date()): round(100 * v, 1) for k, v in s.tail(4).items()})
z = a["2021":"2026-11-30"]; m = (1 + z).resample("ME").prod() - 1; w = (1 + z).resample("W").prod() - 1; nz = z[z != 0]
print("green: days %.0f%% of days with a trade (%d), weeks %.0f%%, months %.0f%%; months t %.1f, months 2025-26 t %.1f" % (100 * (nz > 0).mean(), len(nz), 100 * (w[w != 0] > 0).mean(), 100 * (m > 0).mean(), m.mean() / m.std() * len(m) ** .5, m["2025":].mean() / m["2025":].std() * len(m["2025":]) ** .5))
# events of the 12-version form
t = pd.concat([d.assign(g=i) for i, (_, d) in enumerate(T12)]); t["p"] = t.r * t.w / 12; e = t.groupby("e").agg(p=("p", "sum"), r=("r", "mean")); M = B.M.loc[e.index]; e["day"] = M.t.dt.normalize().to_numpy(); e["sym"] = M.sym.to_numpy(); e["y"] = M.t.dt.year.to_numpy(); e["bar"] = B.bar[e.index]; e = e[e.y >= 2021]
print("12: fills", len(e), "won %.1f%%" % (100 * (e.r > 0).mean()), "average %.2f%%" % (100 * e.r.mean()), "days", e.day.nunique()); c = e.groupby("day").agg(n=("sym", "nunique"), p=("p", "sum")); big = c[c.n >= 10]; print("days with 10+ coins:", len(big), "won %.0f%%" % (100 * (big.p > 0).mean()), "points %.1f of %.1f; other days %.1f" % (100 * big.p.sum(), 100 * c.p.sum(), 100 * c[c.n < 10].p.sum()))
print("top coins", e.groupby("sym").p.sum().sort_values().tail(6).mul(100).round(1).to_dict(), "best single fills", [(B.M.sym[k], str(B.M.t[k])[:16], int(B.M.m[k]), round(100 * r, 1)) for k, r in e.r.sort_values().tail(6).items()])
# how much of the profit exists already at the end of the bar that filled
k = t.e.to_numpy(); inb = B.px[k, 1] / B.F[k] - 1; yy = B.M.t.dt.year.to_numpy()[k]; ok = yy >= 2021; wt = (t.w / 12).to_numpy()
print("profit made by the end of the filling bar: %.1f points of %.1f gross" % (100 * (inb * wt)[ok].sum(), 100 * ((t.r + .0014).to_numpy() * wt)[ok].sum()))
# marks at the lows of every 15-minute bar, 384 versions, as weights by fill and bar; hedgeless and long only so the low is the worst case
def lows(grid, B, day):                                       # account value path of one day against the evening before, averaged over versions
    d0 = (pd.Timestamp(day, tz="UTC") - DAYS[0]).days * 96; out = np.zeros(97); hold = np.zeros(97)
    for g in grid:
        _, tr = B.run(g, True); f = B.bar[tr.e]; sel = (f >= d0 - 96) & (f < d0 + 96); r = tr[sel]
        for ev, x, tot, w_ in zip(r.e, r.x, r.r, r.w):
            i0 = B.bar[ev] - d0
            for j in range(max(i0, 0), 96):
                o = j - i0
                if o < x: out[j] += w_ * (np.nan_to_num(B.lo[ev, o], nan=B.px[ev, o]) / B.F[ev] - 1); hold[j] += w_
                else: out[j] += w_ * tot
    return out[:96] / len(grid), hold[:96] / len(grid)
for day in ("2025-10-10", "2021-05-19", "2024-08-05", "2022-05-12", "2024-04-13"):
    o, h = lows(GRID, B, day); print(day, "worst mark at the lows %.1f%% at %02d:%02d, invested then %.0f%%" % (100 * o.min(), o.argmin() // 4, o.argmin() % 4 * 15, 100 * h[o.argmin()]), "| day ended %.1f%%" % (100 * a[pd.Timestamp(day, tz="UTC")]))
b = pd.read_parquet(R / "round16/p2_data/binance/1h/BTCUSDT.parquet", columns=["open"]).open[lambda v: v.index.hour == 0]; br = b.pct_change().shift(-1).reindex(z.index).fillna(0); X_ = np.c_[np.ones(len(z)), br]; co, *_ = np.linalg.lstsq(X_, z, rcond=None); print("beta to BTC %.3f, alpha %.1f%% a year" % (co[1], 36525 * co[0]))
del B
both(Book(mult=2.), "2x costs"); both(Book(slip=.01), "market sales 1% worse"); both(Book(touch=0.), "sell order fills at the touch")
for th in (.01, .02):
    if os.path.exists(D / f"cn_ev_{th}.npz"): both(Book(thr=th), f"must trade {int(th * 100)}% through")
