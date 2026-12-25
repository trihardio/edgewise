"""Few Auction Picks, final rule. 120 versions: side (both, short, long) x names a side (3, 5, 7, 10) x expected edge at the limit (0, 20, 40, 60, 90 bps) x stock trades $50m or $200m a day. Each January the 20 with the best Sharpe at 1.5x costs on all earlier years (from 2013) share the account equally for a year; a version puts 1/(2 x names) in a pick.
Writes data/roll.parquet: every pick with its share of the account, for five draws of the 09:27 miss and the lab's scores."""
from auc5 import *
VG = list(itertools.product(("both", "short", "long"), (3, 5, 7, 10), (0, 20, 40, 60, 90), (5e7, 2e8)))
def wg(x, v): s, M, g, a = v; return np.where((x.rk <= M) & (x.side * x.x0 > g) & (x.adv >= a) & ((s == "both") | (x.side == (-1 if s == "short" else 1))), 1 / (2 * M), 0.)
def make(src, n=20, how=1.5, first=2015):
    x = P[P.src == src].reset_index(drop=True); W = np.column_stack([wg(x, v) for v in VG]).astype("float32"); R = np.column_stack([account(x, W[:, i].astype(float), ALL, 18_500., how).ret for i in range(len(VG))]); yr, xy = ALL.year.to_numpy(), x.d.dt.year.to_numpy(); w = np.zeros(len(x)); pk = {}
    for y in range(first, 2027):
        r = R[yr < y]; s = r.mean(0) / np.where(r.std(0) > 0, r.std(0), 9); t = np.argsort(-s)[:n]; pk[y] = [VG[i] for i in t]; w[xy == y] = W[xy == y][:, t].mean(1)
    k = w > 0; return x[k].assign(w=w[k]), pk
if __name__ == "__main__":
    O, A = [], []; days = ALL[ALL >= "2015"]
    for src in [f"own{i}" for i in range(5)] + ["lab"]:
        x, pk = make(src); O.append(x); a, b, c = (account(x, x.w.to_numpy(), days, 37_000., m) for m in (1., 2., 3.)); A.append(a.ret); print(f"{src}: 1x {st(a.ret)} | 2x costs {st(b.ret)} | 3x costs {st(c.ret)} | since 2022 {st(a.ret, '2022')}, 2x {st(b.ret, '2022')} | names {a.n.mean() / 2:.1f}, days traded {(a.n > 0).mean():.2f}, long {a.L.mean():.3f} short {a.S.mean():.3f} most gross {(a.L + a.S).max():.2f} one name {x.w.max():.3f} worst day {100 * a.ret.min():.1f}\n    {yrs(a.ret)}", flush=True)
    m = pd.concat(A[:5], axis=1, keys=range(5)); print("five draws: mean a year", round(100 * ((1 + m).prod() ** (252 / len(m)) - 1).mean(), 1), "Sharpe", round(m.apply(sh).mean(), 2), "nearest the mean:", int((m.apply(sh) - m.apply(sh).mean()).abs().idxmin()), "without the best year", [round(sh(m[i][m.index.year != m[i].groupby(m.index.year).sum().idxmax()]), 2) for i in range(5)], "without best 20 days", [round(sh(m[i].sort_values()[:-20]), 2) for i in range(5)])
    pd.concat(O).to_parquet(D / "roll.parquet"); print("n of versions 10, 40, 60:", [(n, st(account(*(lambda x: (x, x.w.to_numpy()))(make("own1", n)[0]), days, 37_000.).ret)) for n in (10, 40, 60)])
