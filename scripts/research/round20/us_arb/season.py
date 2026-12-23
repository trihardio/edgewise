"""Closed-end funds by calendar month, and year-end tax selling: funds down most since January, bought in December. Average fund and the Shield."""
from stress import *
e = np.where(elig, ens, np.nan); y, raw = one(e); y = y["2006":]; a = avg["2006":]
m = lambda s: 100 * ((1 + s).resample("ME").prod() - 1); A = pd.DataFrame(dict(shield=m(y), avg=m(a))); g = A.groupby(A.index.month); print(pd.concat([g.mean().round(2), (g.mean() / g.std() * g.size().values[:, None] ** .5).round(1).add_suffix("_t")], axis=1).T.to_string())
nR = pd.DataFrame(np.log1p(R), ix); cum = nR.cumsum(); pxd = pd.DataFrame(p["disc"], ix)
rows = []
for yr in range(2005, 2026):
    d = ix[ix.year == yr]; dec = d[d.month == 12]
    if len(dec) < 15: continue
    s0_ = ix.get_loc(d[0])
    for nm, k in (("5 Dec", 4), ("12 Dec", 8), ("19 Dec", 13)):
        i = ix.get_loc(dec[k]); el = elig[i] & np.isfinite(p["disc"][i]) & np.isfinite(ens[i]); ytd = (cum.iloc[i] - cum.iloc[s0_]).to_numpy(); w = np.flatnonzero(el); lo = w[np.argsort(ytd[w])[:max(10, len(w) // 5)]]; best = lo[np.argsort(-ens[i][lo])[:10]]
        for H_ in (12, 20, 30):
            f = lambda q: float(np.mean(np.exp((cum.iloc[min(i + 1 + H_, len(ix) - 1)] - cum.iloc[i + 1]).to_numpy()[q]) - 1)); rows.append((yr, nm, H_, f(w), f(lo), f(best), f(w[np.argsort(-ens[i][w])[:10]])))
z = pd.DataFrame(rows, columns="y start hold avg losers losers_best10 best10".split()); t = lambda s: s.mean() / s.std() * len(s) ** .5
q = z.assign(l_x=z.losers - z.avg, lb_x=z.losers_best10 - z.avg, b_x=z.best10 - z.avg); print((100 * q.groupby(["start", "hold"])[["avg", "losers", "losers_best10", "best10", "l_x", "lb_x", "b_x"]].mean()).round(2).to_string()); print("t of excess", q.groupby(["start", "hold"])[["avg", "l_x", "lb_x", "b_x"]].agg(t).round(1).to_string())
