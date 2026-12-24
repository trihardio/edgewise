"""Book of small companies that raise their guidance. 72 versions: cap up to $300m, 600m or 1bn; hold 21, 42, 63 or 84 sessions; 10 or 20 slots; any opening, opening up, or not down more than 3%. Each January the best five by Sharpe on earlier years, a fifth each."""
from book22 import *
import itertools
d1 = int(np.searchsorted(yr, 2012)); GRID = list(itertools.product((3e8, 6e8, 1e9), (21, 42, 63, 84), (10, 20), (-9, -.03, 0.)))
def load():
    e = pd.read_parquet(W / "raise.parquet"); e = e[(e.p >= 2) & (e.hs < .015) & (e.since > 63) & (e.mc >= 3e7)].copy(); e["sc"] = -np.log(e.mc); return e
def ev(e, v):
    """the opening is known when we buy (order at the open of the first session: the filter on the opening jump is applied to buys at the CLOSE instead, see `late`)"""
    return e[(e.mc < v[0]) & (e.gap >= v[3])]
def grid(e, late=False, **k):
    """versions with a filter on the opening cannot also buy that opening: they buy the first close"""
    G, I_, TR = [], [], []
    for v in GRID:
        u = ev(e, v)
        if v[3] > -9 or late: u = u.assign(io=False)
        r, i, t = book(u, v[1], v[2], d0=d1, **k); G.append(r); I_.append(i); TR.append(t)
    return np.array(G), np.array(I_), TR
def roll(G, I_, top=5, y0=2015, key="sharpe"):
    r, i, ch = np.zeros(T), np.zeros(T), {}
    for y in range(y0, 2027): a, b = np.searchsorted(yr, y), np.searchsorted(yr, y + 1); p = G[:, d1:a]; s = p.mean(1) / (p.std(1) + 1e-9); q = np.argsort(-s)[:top]; ch[y] = q; r[a:b], i[a:b] = G[q, a:b].mean(0), I_[q, a:b].mean(0)
    return r, i, ch
if __name__ == "__main__":
    e = load(); a5 = int(np.searchsorted(yr, 2015)); G, I_, TR = grid(e); np.savez(W / "raise_grid.npz", G=G.astype("f4"), I=I_.astype("f4")); S = np.array([st(g, a5)["cagr"] for g in G]); print("versions", len(S), "median a year %.1f, worst %.1f, best %.1f" % (np.median(S), S.min(), S.max()), "median Sharpe %.2f" % np.median([st(g, a5)["sh"] for g in G]))
    line("IWM", IWM, a=a5); line("SPY", SPY, a=a5); r, i, ch = roll(G, I_); line("rolling best five", r, i, a5); line("  hedged with IWM", hedged(r, i), a=a5); print("  2015", years(r, 2015)[:4], "chosen 2026", [GRID[q] for q in ch[2026]])
    for v in ((1e9, 63, 20, -9), (1e9, 42, 20, -9), (6e8, 63, 20, -9), (1e9, 63, 20, 0.)): q = GRID.index(v); line(f"fixed {v}", G[q], I_[q], a5); line("   hedged", hedged(G[q], I_[q]), a=a5); t = TR[q]; print("   trades", len(t), "win", (t.ret > 0).mean().round(2), "mean", t.ret.mean().round(4), "median", t.ret.median().round(4))
    q = GRID.index((1e9, 63, 20, -9))
    for n, k in (("2x cost", dict(cost=2.)), ("open pays 2 spreads", dict(oc=2.))): line(f"fixed, {n}", *book(ev(e, GRID[q]), 63, 20, d0=d1, **k)[:2], a5)
    line("fixed, first close", *book(ev(e, GRID[q]).assign(io=False), 63, 20, d0=d1)[:2], a5); u = ev(e, GRID[q]).assign(io=False); u["ent"] += 1; line("fixed, one session late at the close", *book(u, 63, 20, d0=d1)[:2], a5)
