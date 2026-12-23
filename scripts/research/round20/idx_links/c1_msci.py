"""MSCI Indonesia changes 2015-2026: average excess path around the announcement and the effective close."""
from ln import *
p = load("2014-06-01", ("O", "Cf", "U", "v20", "tr", "R", "X")); idx, pos = p["idx"], p["pos"]; lg = np.log(p["Cf"]); U = p["U"]; r = np.vstack([np.zeros((1, lg.shape[1])), np.diff(lg, axis=0)]); r = np.nan_to_num(np.clip(r, -.4, .4)); mk = np.nanmean(np.where(U, r, np.nan), 1); cs = np.cumsum(r - np.nan_to_num(mk)[:, None], 0)
e = pd.read_csv(ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_events.csv", parse_dates=["announce", "effective"]).drop_duplicates(["announce", "code", "flow"]); e = e[e.code.isin(pos)]; print(e.groupby(["lists", "flow"]).size().to_dict()); print(e.groupby([e.announce.dt.year, "flow"]).size().unstack().T.to_string())
def path(g, lab):
    out = []
    for q in g.itertuples():
        j = pos[q.code]; a = idx.searchsorted(q.announce, "right") - 1; f = idx.searchsorted(q.effective, "right") - 1   # a: last session closed before the news (MSCI publishes at night in Europe); f: effective close
        if a < 60 or f + 1 >= len(idx) or not np.isfinite(lg[a, j]): continue
        w = lambda x, y: 100 * (cs[min(y, len(idx) - 1), j] - cs[x, j])
        out.append((q.announce.year, w(a - 60, a - 20), w(a - 20, a - 10), w(a - 10, a), w(a, a + 1), w(a + 1, f), w(f - 1, f), w(f, f + 5), w(f, f + 20) if f + 20 < len(idx) else np.nan, w(f, f + 60) if f + 60 < len(idx) else np.nan))
    o = pd.DataFrame(out, columns="y -60:-20 -20:-10 -10:0 0:1 1:eff effday eff:+5 eff:+20 eff:+60".split()).set_index("y"); z = pd.DataFrame(dict(mean=o.mean(), med=o.median(), t=o.mean() / o.std() * o.notna().sum() ** .5, early=o[o.index <= 2020].mean(), late=o[o.index > 2020].mean())); print(f"\n{lab} n {len(o)}"); print(z.round(1).T.to_string())
for fl in ("BUY", "SELL"): path(e[e.flow == fl], fl)
for l in ("sc_add", "st_add", "sc_del", "st_del"): 
    g = e[e.lists == l]
    if len(g) > 8: path(g, l)
log("c1_msci", 1, "paths only")
