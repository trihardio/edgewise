"""A business group lists a new company. What do its older listed members do before and after the first trading day?"""
from ln import *
from groups import table
p = load("2005-01-01", ("O", "Cf", "U", "v20", "tr", "R", "tick")); idx, pos, U = p["idx"], p["pos"], p["U"]; T, N = U.shape; g = table(); g = g[g.code.isin(pos)]
first = {c: (np.argmax(p["tr"][:, pos[c]]) if p["tr"][:, pos[c]].any() else -1) for c in g.code.unique()}; C = p["Cf"]; lg = np.log(C); r = np.nan_to_num(np.clip(np.vstack([np.zeros((1, N)), np.diff(lg, axis=0)]), -.4, .4)); mk = np.nanmean(np.where(U, r, np.nan), 1); cs = np.cumsum(r - np.nan_to_num(mk)[:, None], 0); ab = np.cumsum(r, 0)
rows = []
for q in g.itertuples():
    f = first[q.code]
    if f < 130 or idx[f] < q.a - pd.Timedelta(days=400): continue
    sib = g[(g.g == q.g) & (g.code != q.code)]
    for s in sib.itertuples():
        j = pos[s.code]; 
        if idx[f] < s.a or idx[f] > s.b or first[s.code] > f - 120 or not U[max(f - 40, 0), j]: continue
        w = lambda a, b, M=cs: 100 * (M[min(f + b, T - 1), j] - M[f + a, j]) if f + b < T else np.nan
        rows.append((q.g, q.code, idx[f].date(), s.code, w(-120, -60), w(-60, -25), w(-25, -10), w(-10, -1), w(-1, 0), w(0, 5), w(0, 20), w(20, 60), w(-25, -1, ab)))
R = pd.DataFrame(rows, columns="g new date sib -120:-60 -60:-25 -25:-10 -10:-1 day 0:5 0:20 20:60 abs-25:-1".split()); R.to_csv(D / "ipo_events.csv", index=False); ks = list(R.columns[4:]); E = R.groupby(["g", "new", "date"])[ks].mean()
z = pd.DataFrame(dict(mean=E.mean(), med=E.median(), t=E.mean() / E.std() * len(E) ** .5, early=E[E.index.get_level_values(2).map(lambda d: d.year) <= 2019].mean(), late=E[E.index.get_level_values(2).map(lambda d: d.year) > 2019].mean(), win=(E > 0).mean() * 100)); print("events", len(E), "pairs", len(R)); print(z.round(1).T.to_string()); print(E.round(0)[["-60:-25", "-25:-10", "-10:-1", "0:20"]].reset_index().tail(38).to_string(index=False, header=False))
log("g1_ipo", 1, "sibling paths around a group listing")
