"""Insider Scorecard with the dead companies in: counts, scores, books in one simulator (review_us_books_2/sim.c, twelve settings averaged), true-share and harsh versions. -> data/ins_run.npz"""
from fdlib import *; import duckdb
V12 = [(h, p, n) for h in (3, 5, 10) for p in (.95, .90) for n in (5, 10)]; S13 = int(np.searchsorted(days, np.datetime64("2013-01-01"))); K13 = dict(a="2013-01-01"); K24 = dict(a="2024-01-01", e="2026-04-01"); m24 = (days >= np.datetime64("2024-01-01")) & (days < np.datetime64("2026-04-01"))
def bk(R, x, cost=1., eos=None, tr=False):
    o, t = [], []
    for h, p, n in V12:
        s = np.nan_to_num(x[f"q{h}"].values, nan=-1); k = np.flatnonzero((s >= p) & x.ok.values); k = k[np.lexsort((-s[k], x.i.values[k]))]; r = sim(R, x.i.values[k], x.j.values[k], (x.eo.values if eos is None else eos[n])[k].astype("f8"), x.cM.values[k] * cost, h, n, s0=S13); o.append(r[0]); t.append(pd.DataFrame(dict(row=k[r[2]], x=r[3], n=n)))
    return (np.mean(o, 0), pd.concat(t)) if tr else np.mean(o, 0)
xl = pd.read_parquet(LAB / "data/ins.parquet"); xl = xl[xl.ok].reset_index(drop=True)
def tab(m): x = pd.read_parquet(W / f"ins_{m}.parquet"); x["ok"] = ~x.nofill & (x.i < T); return x
xo, xn = tab("old"), tab("new"); out = {}
print("== counts by year: events that pass the filters; dead = no longer trading today")
for nm, x in (("old", xo), ("new", xn)):
    x["dead"] = x.end > 0; q = x[["q3", "q5", "q10"]].max(axis=1); g = x[x.y >= 2013].groupby("y"); d = x.dead; print(nm); print(pd.DataFrame(dict(events=g.size(), dead=d[x.y >= 2013].groupby(x.y).sum(), dead_filled=(d & x.ok)[x.y >= 2013].groupby(x.y).sum(), top10_live=(q >= .9)[~d & (x.y >= 2013)].groupby(x.y).mean().round(3), top10_dead=(q >= .9)[d & (x.y >= 2013)].groupby(x.y).mean().round(3))).T.to_string())
def grp(x): return np.select([(x.src == 1) & (x.end == 0), x.src == 1, (x.snap > 0) & (x.end > 0), (x.end > 0)], ["Yahoo, alive", "Yahoo, ended 2024+", "SEC + snapshot, dead", "SEC only, dead"], "SEC, alive")
for nm, x in (("old", xo), ("new", xn)):
    for lab, lo in (("all events", 0), ("scored .90 and up", .9)): w = x[x.ok & (x.y.between(2013, 2023)) & (x.q5 >= lo)]; g = w.assign(g=grp(w), n5=w.t5 - 2 * w.cM).groupby("g"); print(nm, lab, "2013-23, 5 sessions: over IWM before costs | after costs | n", {k: (round(100 * v.a5.clip(-.6, 1).mean(), 2), round(100 * v.n5.clip(-.6, 1).mean(), 2), len(v)) for k, v in g})
Ro = panel(); b0 = bk(Ro, xl); show("as reviewed (his table, scores)", b0, **K13); o1, to = bk(Ro, xo, tr=True); show("my rebuild of the lab's table", o1, **K13); del Ro
Rn = paths("new"); n1, tn = bk(Rn, xn, tr=True); show("dead in", n1, **K13); show("dead in, 2x costs", bk(Rn, xn, 2.), **K13); show("rebuilt lab table on the new paths", bk(Rn, xo), **K13)
nd = xn.copy(); nd["ok"] &= ~((nd.src == 0) & (nd.end > 0)); show("new table without the dead", bk(Rn, nd), **K13)
for nm, x, t in (("old", xo, to), ("new", xn, tn)): g = grp(x)[t.row.values]; print(nm, "purchases by kind: share, mean result after costs", {k: (round((g == k).mean(), 3), round(100 * t.x.values[g == k].mean(), 2)) for k in np.unique(g)})
# true share: dead companies' purchases without a price near the trade date, a price before the filing or a fill
lost = pd.read_csv(W / "ins_lost_new.csv"); lost = lost[lost.noprice & lost.nod & (lost.val > 5e4)].drop_duplicates(["j", "k"]); lost["y"] = yr[np.minimum(lost.k, T - 1)]; ln = lost.groupby("y").size(); dd = xn[xn.dead]; allp = pd.read_parquet(UF / "buys.parquet", columns=["cik"]); hv = dd[dd.ok].groupby("y").size(); nf = dd[~dd.ok].groupby("y").size()
rate = {y: (ln.get(y, 0) * .8 + nf.get(y, 0)) / max(hv.get(y, 1), 1) for y in range(2013, 2027)}; print("dead companies' purchases without a price, per priced one", {y: round(v, 2) for y, v in rate.items()})
picks = np.flatnonzero((xn.dead & xn.ok & (xn[["q3", "q5", "q10"]].max(axis=1) >= .9)).values); t = tn.merge(xn[["dead"]], left_on="row", right_index=True); md = {h: (xn.loc[picks, f"t{h}"] - 2 * xn.loc[picks, "cM"]).clip(-1, 1).mean() for h in (3, 5, 10)}; print("dead picks, mean result after costs by holding time", {h: round(100 * v, 2) for h, v in md.items()}, "n", len(picks))
def weighted(seed, harsh=None):
    """copies of dead picks in the missing proportion; harsh: the copies do not earn their own path but lose `harsh` a session"""
    g = np.random.default_rng(seed); u = np.array([rate[y] for y in xn.y.values[picks]]); c = np.floor(u).astype(int) + (g.random(len(u)) < u % 1); rows = np.repeat(picks, c); cp = xn.iloc[rows].copy(); cp["j"] = N + np.arange(len(cp)); Rx = np.empty((T, N + len(cp)), "f4"); Rx[:, :N] = Rn; Rx[:, N:] = Rn[:, xn.j.values[rows]] if harsh is None else harsh
    if harsh is not None: cp["eo"] = np.nan; cp["cM"] = 0.
    cp["i"] = np.minimum(cp.i + g.integers(0, 3, len(cp)), T - 12); return bk(Rx, pd.concat([xn, cp], ignore_index=True)), len(cp)
W1 = [weighted(s) for s in range(4)]; w1 = np.mean([a for a, _ in W1], 0); show("dead at their true share (4 draws)", w1, **K13); loss = min(np.log1p(md[5]) / 5, np.log1p(md[10]) / 10, np.log1p(md[3]) / 3); print("harsh loss a session", round(100 * loss, 3)); W2 = [weighted(s, np.expm1(loss)) for s in range(4)]; w2 = np.mean([a for a, _ in W2], 0); show("harsh bound", w2, **K13)
print("== January 2024 to March 2026, opening"); [show(nm, r, **K24) for nm, r in (("as reviewed", b0), ("my rebuild", o1), ("dead in", n1), ("true share", w1), ("harsh", w2))]
print("== 2016 on"); [show(nm, r) for nm, r in (("as reviewed", b0), ("my rebuild", o1), ("dead in", n1), ("true share", w1), ("harsh", w2))]
np.savez(W / "ins_run.npz", b0=b0, o1=o1, n1=n1, w1=w1, w2=w2)
