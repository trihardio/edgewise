"""Overlooked Results: small companies whose published figures are good, bought when hardly anybody reads them.
J = the first session after an earnings release (8-K 2.02) closes up by more than x%, cap from $40m; ranked by a ridge fitted each January on earlier jumps only (jr.py, lam 1); bought at the next open.
R = the first 8-K in 63 sessions that raises the company's own guidance; bought at the first open after the SEC accepted it (accepted 9:00 to 9:25: that day's close).
216 versions; each January the best five by Sharpe since 2015 trade the next year. $2+, half-spread under 1.5%, equal slots, no stop, idle money in 3-month bills. Hedged: short IWM for the invested part of the evening before."""
from book22 import *
import itertools
GRID = list(itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (21, 42, 63), (20, 30), (0, 6e8, 1e9))); d1 = int(np.searchsorted(yr, 2015)); a6 = int(np.searchsorted(yr, 2016)); C = ["j", "k", "ent", "io", "hs", "mc", "sc", "p", "dv20"]
def tables(late_r=False):
    e = pd.read_parquet(W / "k8_tab.parquet"); e["sc"] = np.load(W / "jr.npz")["jr1.0"]; e = e[np.isfinite(e.sc) & (e.p0 >= 2) & (e.day0 > .03)].copy(); e["hs"] = spread(e.j.values, e.ent.values, e.mc.values); e = e[e.hs < .015]; e["p"] = e.p0
    r = pd.read_parquet(W / "raise.parquet"); r = r[(r.p >= 2) & (r.hs < .015) & (r.since > 63) & (r.mc >= 4e7) & (r.mc < 1e9)].copy(); r["sc"] = .9; t = r.et.dt.hour * 60 + r.et.dt.minute; same = r.et.values.astype("datetime64[D]") == days[r.k.values]; r["io"] = r.io & ~(same & (t >= 540)) & (not late_r); return e, r
def events(e, r, v):
    q = e[(e.mc < v[0]) & (e.day0 > v[1]) & (e.sc > v[2])][C].assign(kind="J"); w = r[r.mc < v[5]][C].assign(kind="R"); u = pd.concat([w, q]).sort_values(["j", "ent"]); return u[~(u.j.eq(u.j.shift(1)) & (u.ent - u.ent.shift(1) < 5))]
def grid(e, r, only=None, **k):
    G, I_, TR = np.zeros((len(GRID), T)), np.zeros((len(GRID), T)), [None] * len(GRID)
    for n, v in enumerate(GRID):
        if only is None or n in only: G[n], I_[n], TR[n] = book(events(e, r, v), v[3], v[4], d0=d1, **k)
    return G, I_, TR
def roll(G, I_=None, top=5, ch=None, y0=2016):
    r, i = np.zeros(T), np.zeros(T); c = {} if ch is None else ch
    for y in range(y0, 2027):
        a, b = np.searchsorted(yr, y), np.searchsorted(yr, y + 1)
        if ch is None: p = G[:, d1:a]; c[y] = np.argsort(-p.mean(1) / (p.std(1) + 1e-9))[:top]
        r[a:b] = G[c[y], a:b].mean(0)
        if I_ is not None: i[a:b] = I_[c[y], a:b].mean(0)
    return r, i, c
if __name__ == "__main__":
    e, r = tables(); print("J rows", len(e), "R rows", len(r), "R at the open", r.io.mean().round(2)); G, I_, TR = grid(e, r); np.savez(W / "final_grid.npz", G=G.astype("f4"), I=I_.astype("f4")); S = [st(g, a6) for g in G]; q = np.array([s["cagr"] for s in S]); sh = np.array([s["sh"] for s in S]); print("216 versions from 2016: a year worst %.1f median %.1f best %.1f; Sharpe worst %.2f median %.2f best %.2f" % (q.min(), np.median(q), q.max(), sh.min(), np.median(sh), sh.max()))
    for nm, g in enumerate(("cap", "jump", "rank", "hold", "slots", "R cap")): print("  ", g, {v: (round(float(q[[x[nm] == v for x in GRID]].mean()), 1), round(float(sh[[x[nm] == v for x in GRID]].mean()), 2)) for v in sorted({x[nm] for x in GRID})})
    x, i, c = roll(G, I_); line("ROLLING best five", x, i); line("  hedged", hedged(x, i)); print("  chosen", {y: [GRID[z] for z in v][:2] for y, v in c.items() if y in (2016, 2019, 2023, 2026)})
    x2, i2, _ = roll(G, I_, top=20); line("rolling best twenty", x2, i2); line("  hedged", hedged(x2, i2)); m, mi = G.mean(0), I_.mean(0); line("mean of all 216", m, mi); line("  hedged", hedged(m, mi)); line("IWM", IWM); line("SPY", SPY)
    G2, _, _ = grid(e, r, cost=2.); y_, _, _ = roll(G2, I_, ch=c); line("rolling at 2x costs", y_); line("  hedged", hedged(y_, i)); z_, zi, _ = roll(G2, I_); np.savez(W / "final_roll.npz", x=x, i=i, two=y_)
