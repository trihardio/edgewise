"""Corrected chain (types chosen without the false 50% gains), its statistics, and the hand-set young-stock fee of 2021 to 2023 removed or applied to every year. -> returns_paper_sellers_corrected.csv"""
import neigh as M
from neigh import *
s = pd.read_parquet(W / "lib_e.parquet", columns=["o", "s63"]).set_index("o").s63
def fixed(e):
    q = e.copy(); L = F.LAST[q.j.values]; K = q.ent.values; dead = L < K + 63; bad = dead & (F.END[q.j.values] == 2) & (L < T - 1) & (L + 1 < K + 63); v = np.where(bad, q.x63.values + .5 * np.exp(s.reindex(q.index).values), np.where(dead, q.x63.values, q.a63.values)); q["net"] = -np.clip(v, -1, 3) - q.f2 * .25 - 2 * F.side_cost(q.mc.values) - .001; return q
q = fixed(e); r = chain(q, types(q)); d = pd.DatetimeIndex(F.days[t][t >= np.searchsorted(yr, 2015)]); c = pd.Series(r[0], d, name="ret"); c.rename_axis("date").to_csv(Path(__file__).parent / "returns_paper_sellers_corrected.csv"); print("corrected", st(r[0]))
yy = d.year; g = (1 + c).groupby(yy).prod() - 1; b = g.idxmax(); print((100 * g).round(1).to_dict()); print("without", b, st(c[yy != b])); print("2x leverage", st(2 * c), "| from 2017", st(c["2017":]))
P_ = []
for Y in range(2015, 2027):
    x = F.rule(q, types(q), Y, 2.5, .02)
    if x: A = types(q); o = np.unique(np.concatenate([A[a[2]] for a in x])); w = q.loc[o]; P_.append(w[w.y == Y])
p = pd.concat(P_); print("main picks next year, net v matched", [round(float(v), 4) for v in F.tstat(p.net, p.k // 5)], "63-session blocks t", round(float(F.tstat(p.net, p.k // 63)[1]), 2)); print({int(y): round(100 * float(v), 1) for y, v in p.groupby("y").net.mean().items()})
I = F.B["IWM"][t][t >= np.searchsorted(yr, 2015)]; S = F.B["SPY"][t][t >= np.searchsorted(yr, 2015)]; X = np.c_[np.ones(len(I)), I, S]; bb = np.linalg.lstsq(X, c.values, rcond=None)[0]; u = c.values - X @ bb; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * u.var()); print("alpha", round(25200 * bb[0], 2), "t", round(bb[0] / se[0], 2), "beta", bb[1:].round(2)); print("SPY sharpe", round(S.mean() / S.std() * 252 ** .5, 2))
import allbooks as AB
FE = AB.feemat(); FP = AB.agecol()
for nm, ys in (("no hand-set fee for young stocks", ()), ("30% for young stocks in every year", tuple(range(2009, 2028)))):
    F3 = np.zeros((T, F.N), "f4")
    for a in range(0, T, 250):
        t_ = np.arange(a, min(a + 250, T)); x = np.array(FE[a:a + 250]); x = np.where(x < .02, 1.5 * x, 3 * x); yng = ((t_[:, None] - FP[None, :]) < 500) & np.isin(yr[t_], ys)[:, None]; F3[a:a + 250] = np.clip(np.where(yng, np.maximum(x, .30), x), 0, 3)
    M.F3 = F3; e2 = e.copy(); e2["f2"] = F3[e2.k.values, e2.j.values]; old = e2.copy(); old["net"] = e.net + (e.f2 - old.f2) * .25; M.go("lab rule, " + nm, old, types(old)); q2 = fixed(e2); M.go("corrected, " + nm, q2, types(q2))
