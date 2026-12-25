"""Few Auction Picks: rolling proof. Versions: side (both, short) x names a side (3, 5, 7, 10) x expected edge (20, 40, 60, 90 bps) = 32, all in one account, or the January pick (best Sharpe at 1.5x costs on earlier years).
A version puts 1/M of `half` in a name. Five draws of the 09:27 miss. US money $37,000."""
from auc2 import *
import itertools
VS = list(itertools.product(("both", "short"), (3, 5, 7, 10), (20, 40, 60, 90)))
P = pd.read_parquet(D / "auc_picks.parquet"); ALL = pd.DatetimeIndex(np.sort(P.d.unique()))
def wv(x, v): s, M, g = v; return np.where((x.rk <= M) & (x.side * x.x0 > g) & ((s == "both") | (x.side < 0)), 1 / (2 * M), 0.)
def wall(x): return sum(wv(x, v) for v in VS) / len(VS)
def run(src, money=18_500., mults=(1., 2.), lev=1., wf=wall, days=ALL):
    x = P[P.src == src]; w = wf(x) * lev; k = w > 0; x, w = x[k], w[k]; return x, w, [account(x, w, days, money, m) for m in mults]
sh = lambda r: r.mean() / r.std() * 252 ** .5
if __name__ == "__main__":
    A = []
    for src in [f"own{i}" for i in range(5)] + ["lab"]:
        x, w, (a, b) = run(src, lev=2.); y = a["2015":]; A.append(a.ret["2015":]); e = pd.Series(w * (x.side * x.e).to_numpy(), x.d.to_numpy())
        print(f"{src} ALL IN ONE, twice the size: 1x {st(a.ret)} | 2x costs {st(b.ret)} | since 2022 {st(a.ret, '2022')} , 2x {st(b.ret, '2022')} | names {y.n.mean() / 2:.1f} days with a trade {(y.n > 0).mean():.2f} long {y.L.mean():.3f} short {y.S.mean():.3f} most gross {(y.L + y.S).max():.2f} one name most {w.max():.3f} worst day {100 * y.ret.min():.1f} worst pick on the account {100 * e.min():.1f}\n    {yrs(a.ret['2015':])}")
        x = P[P.src == src]; r = {v: account(x, wv(x, v) * 2, ALL, 18_500., 1.5).ret for v in VS}; r1 = {v: account(x, wv(x, v) * 2, ALL, 18_500.).ret for v in VS}; pick, z = [], []
        for y_ in range(2015, 2027): b_ = max(VS, key=lambda v: sh(r[v][:str(y_ - 1)])); pick.append("%s%d/%d" % (b_[0][0], b_[1], b_[2])); z.append(r1[b_][str(y_)])
        z = pd.concat(z); print(f"    January pick: {st(z)} since 2022 {st(z, '2022')} | {' '.join(pick)}", flush=True)
    m = pd.concat(A[:5], axis=1); print("own mean Sharpe", round(m.apply(sh).mean(), 2), "a year", round(100 * (((1 + m).prod()) ** (252 / len(m)) - 1).mean(), 1), "without the best year", [round(sh(m.iloc[:, i][m.index.year != m.iloc[:, i].groupby(m.index.year).sum().idxmax()]), 2) for i in range(5)])
    x, w, (a, b) = run("own1", lev=2.); e = (x.side * x.e).to_numpy(); o = np.argsort(e)[:8]; print("worst picks", [(str(d)[:10], s, int(q), round(100 * v)) for d, s, q, v in zip(x.d.iloc[o], x.sym.iloc[o], x.side.iloc[o], e[o])]); print("win rate", round((e - .001 > 0).mean(), 3), "avg pick bps net", round(1e4 * (e - .001 - .0084 * x.atr.to_numpy()).mean(), 0), "n", len(e))
    r = a.ret["2015":]; q = r.sort_values(ascending=False); print("without best 20 days", st(r[~r.index.isin(q.index[:20])]), "| best 20 days share of sum", round(q[:20].sum() / r.sum(), 2))
