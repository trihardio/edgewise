"""Night twin, same treatment as auc7 and auc8: 120 versions, the 20 best each January held together, picks of $1,000 or more."""
import auc5, auc7; from auc5 import *
auc5.P = auc7.P = P = pd.read_parquet(D / "night_picks.parquet"); ALL = pd.DatetimeIndex(np.sort(P.d.unique())); auc7.ALL = ALL; plain = auc5.account
auc7.account = acc = lambda x, w, days, money=37_000., mult=1.: plain(x, w, days, money, mult, loss=0.)
O, A, B2 = [], [], []; days = ALL[ALL >= "2015"]
for src in [f"own{i}" for i in range(5)]:
    x, pk = auc7.make(src); O.append(x)
    for f in (0, 1000 / 37_000): y = x[x.w >= f]; a, b = (acc(y, y.w.to_numpy(), days, 37_000., m) for m in (1., 2.)); print(f"{src} from {f * 37:.0f}k: 1x {st(a.ret)} | 2x {st(b.ret)} | since 2022 {st(a.ret, '2022')}, 2x {st(b.ret, '2022')} | names {a.n.mean() / 2:.1f} long {a.L.mean():.2f} short {a.S.mean():.2f} most {(a.L + a.S).max():.2f} worst {100 * a.ret.min():.1f}\n    {yrs(a.ret)}", flush=True)
    A.append(a.ret); B2.append(b.ret)
m, m2 = pd.concat(A, axis=1, keys=range(5)), pd.concat(B2, axis=1, keys=range(5)); print("five draws: Sharpe", round(m.apply(sh).mean(), 2), "2x", round(m2.apply(sh).mean(), 2), "since 2022", round(m["2022":].apply(sh).mean(), 2), round(m2["2022":].apply(sh).mean(), 2), "without 2020", round(m[m.index.year != 2020].apply(sh).mean(), 2)); pd.concat(O).to_parquet(D / "roll_night.parquet")
