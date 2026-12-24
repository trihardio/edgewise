"""Thrown Out: daily book. Each company that leaves the Nasdaq-100 between Decembers (not bought, not moved to another exchange) is bought at the first open outside and held H sessions; each place 1/5 of the money (less when more than five are open), the rest in QQQ. Each January the hold and the set (with or without December leavers) with the best earlier record trades the next year."""
from drop import *
C = .0005; e0 = ix("2012-01-03"); evs = [(r.e, r.t, r.n, r.kind == "annual", r.eff) for r in ev.itertuples() if r.e < T - 2]; LG = {i: leg(t, n, e) for i, (e, t, n, a, _) in enumerate(evs)}
def book(H, dec, place=.2, cost=C, skip=lambda eff: False, lag=0):
    """daily return of the book minus QQQ, and number of places"""
    x = np.zeros(T); held = [[] for _ in range(T)]
    for i, (e, t, n, a, eff) in enumerate(evs):
        if (a and not dec) or LG[i] is None or skip(eff): continue
        for d in range(lag, H):
            if e + d < T and d < len(LG[i][0]): held[e + d].append((i, d))
    for t in range(e0, T):
        k = held[t]
        if not k: continue
        w = min(place, 1 / len(k)); s = 0
        for i, d in k:
            q, r = LG[i]; nt = 0 if d == lag else q[d]; s += w * ((1 + nt) * (1 + r[d]) - (1 + (0 if d == lag else on[t])) * (1 + idr[t])) - (2 * w * cost if d in (lag, H - 1) else 0)
        x[t] = s
    return x, np.array([len(k) for k in held])
def st(x, a=None, b=None):
    m = np.arange(T) >= (e0 if a is None else a); m &= np.arange(T) < (T if b is None else b); y = x[m]; return f"{100*y.mean()*252:+.1f}% a year v QQQ, Sharpe of the difference {y.mean()/y.std()*252**.5:.2f}"
if __name__ == "__main__":
    print(); print("BOOK"); V = {(H, dec): book(H, dec)[0] for H in (20, 60, 125, 250) for dec in (0, 1)}
    for v, x in V.items(): print(v, st(x), "| 2012-18", st(x, None, ix("2019-01-01")), "| 2019-26", st(x, ix("2019-01-01")))
    ch = np.zeros(T); c0 = ix("2016-01-01"); pk = []
    for y in range(2016, 2027):
        a, b = ix(f"{y}-01-01"), ix(f"{y+1}-01-01"); best = max(V, key=lambda v: V[v][e0:a].mean() / (V[v][e0:a].std() + 1e-9)); ch[a:b] = V[best][a:b]; pk.append(f"{y}:{best[0]}{'+Dec' if best[1] else ''} {100*V[best][a:b].sum():+.1f}")
    print("ROLLING", st(ch, c0), " ".join(pk)); tot = qqq + ch; q = qqq[c0:]; r = tot[c0:]; n = len(r) / 252; f = lambda r: f"{100*(np.prod(1+r)**(1/n)-1):.1f}% Sharpe {((r-bil[c0:]).mean()/r.std()*252**.5):.2f} worst fall {100*(1-(np.cumprod(1+r)/np.maximum.accumulate(np.cumprod(1+r)))).max():.0f}%"
    print("QQQ with the places", f(r), "| QQQ", f(q)); np.save(D / "drop_chain.npy", ch)
    x, k = book(125, 0); print("fixed 125, during the year: days with a place", round((k[e0:] > 0).mean(), 2), "by year", " ".join(f"{y}:{100*x[yr==y].sum():+.1f}" for y in range(2012, 2027)))
    for tag, s in (("without 2026", lambda e: e >= "2026"), ("without 2020", lambda e: e[:4] == "2020"), ("without TEAM and June 2026", lambda e: e in ("2026-04-20", "2026-06-22"))): print(tag, st(book(125, 0, skip=s)[0]))
    print("2x costs", st(book(125, 0, cost=2 * C)[0]), "| bought ten sessions late", st(book(125, 0, lag=10)[0]))
