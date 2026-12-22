"""Event-time path of the drift, day by day, from the first open after the filing; Yahoo-priced and SEC-priced names apart; by era."""
from lib import *
e = pd.read_parquet(D / "ev1.parquet"); IW = etf("IWM"); RT = terminal(R)
def path(m, nm):
    x = e[m].sort_values("k"); g = x.groupby("j").k.diff(); x = x[~(g < 10)]; x = x[x.k + 21 < T]; k, j = x.k.values, x.j.values
    o = O[k, j]; r0 = R[k, j]; op = (1 + r0) * o - 1; oc = np.where(np.isfinite(o) & (o > .3) & (o < 3), 1 / o - 1, np.nan)  # close(k-1)->open(k), open->close
    f = [nm, len(x), round(100 * np.nanmean(np.clip(op, -.5, 1)), 2), round(100 * np.nanmean(np.clip(oc, -.5, 1) - IW[k]), 2), round(100 * np.nanmedian(oc), 2)]
    c = 0
    for d in (1, 2, 3, 4, 5, 7, 10, 15, 20): f.append(round(100 * np.mean([np.clip(np.prod(1 + RT[k0 + 1:k0 + d + 1, j0]) - np.prod(1 + IW[k0 + 1:k0 + d + 1]), -1, 2) for k0, j0 in zip(k, j)]), 2))
    return f
big = (e.nod >= 3) & (e.val30 > 25e4); sm = e.mc < 1e9; rows = []
for nm, m in {"nod3 250k <1b": big & sm, " Yahoo": big & sm & (SRC[e.j] == 1), " SEC": big & sm & (SRC[e.j] == 0), " 2010-14": big & sm & (e.y < 2015), " 2015-19": big & sm & e.y.between(2015, 2019), " 2020-26": big & sm & (e.y >= 2020), " mc<100m": big & (e.mc < 1e8), " 100-300m": big & e.mc.between(1e8, 3e8), " 300m-1b": big & e.mc.between(3e8, 1e9), " 1-10b": big & e.mc.between(1e9, 1e10),
   "nod1-2 >250k <1b": (e.nod < 3) & (e.val30 > 25e4) & sm, "one buy >1m <1b": (e.val > 1e6) & sm, "ceo >100k <1b": e.role.fillna("").str.contains("CEO|CFO") & (e.val > 1e5) & sm, "val/mc>.5%": (e.val30 / e.mc > .005) & sm, "val/mc>.5% nod3": (e.val30 / e.mc > .005) & sm & (e.nod >= 3), "gap<-3% nod3": big & sm & (e.gap < -.03), "gap>3% nod3": big & sm & (e.gap > .03)}.items(): rows.append(path(m, nm))
print(pd.DataFrame(rows, columns="grp n gap1 open_close med_oc d1 d2 d3 d4 d5 d7 d10 d15 d20".split()).to_string(index=False))
