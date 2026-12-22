"""Route 5: dividends. (a) buy N calendar days before the anniversary of last year's ex-date, stocks that paid at least y%; (b) buy after the ex-date."""
from part import *
m, f, P = setup(); U, k, g = facts(m, f, P); C = m["C"]; idx = P["idx"]; R = m["R"]; u1 = U["1bn"].to_numpy(); O = P["O"]; n = len(O); Of = pd.DataFrame(O).bfill(limit=5).to_numpy(); mp, rows = [], []
y = (m["D"] / R.shift(1)).to_numpy(); ex = [(t, j, y[t, j]) for t, j in zip(*np.where(y > .02)) if y[t, j] < .5]; print("ex-dates with 2%+:", len(ex))
quick = dict(sl=4, f1=1, tp1=2, T=30, buystop=False); slow = dict(sl=5, f1=.5, tp1=2, T=120, buystop=False)
def go(nm, S, exits=True):
    F = fills_open(P, S, START, END); j, t, e = (np.array([x[q] for x in F]) for q in range(3)); o = odd(idx[e]); r = dict(name=nm, n=len(F))
    for h in (5, 10, 20, 30):
        v = 100 * (Of[np.minimum(e + h, n - 1), j] / O[e, j] - 1); r[f"o{h}"], r[f"e{h}"] = np.nanmean(v[o]), np.nanmean(v[~o])
    mp.append(r)
    for en, E in (("tp2,T30", quick), ("half2,T120", slow)): rows.append(line2(f"R5 {nm} {en}", P, F, **E)[0])
for ymin in (.02, .04):
    for lead in (45, 30, 20):
        for gn in ("all", "bull"):
            S = np.zeros_like(u1)
            for t, j, v in ex:
                if v >= ymin:
                    q = idx.searchsorted(idx[t] + pd.Timedelta(days=365 - lead)) - 1
                    if q > t and q < n: S[q, j] = True
            go(f"runup {lead}d y>{ymin:.0%} {gn}", S & u1 & g[gn][:, None])
    for lag in (0, 3):
        for gn in ("all", "bull"):
            S = np.zeros_like(u1)
            for t, j, v in ex:
                if v >= ymin and t + lag < n: S[t + lag, j] = True
            go(f"after ex +{lag} y>{ymin:.0%} {gn}", S & u1 & g[gn][:, None])
print(pd.DataFrame(mp).round(2).to_string(index=False)); show(rows, "name n win be net p5 net2x win_o net_o win_e net_e".split())
