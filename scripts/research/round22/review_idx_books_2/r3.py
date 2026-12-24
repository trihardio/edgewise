"""Neural Three on five days: fills, costs, net seeds, more names; luck draws for both claims; look-ahead check. r3.py <part>"""
from vb import *
part = sys.argv[1]
def n3(t, K=3, px=None, cx=1., band=.02, W5=None):
    if px is not None: sv = t.a["O"].copy(); t.a["O"][:] = np.where(np.isfinite(px), px, sv)     # the voters trade at the same price
    PL = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8"); r = [t.voter(1, (1, K, 4, 0), off=o, W=PL, on=on, w=.2, sized=0, cx=cx) for o in range(5)]; q = t.account(PL, band, rate=0 * t.rate, cmax=1 / K + 1e-9, cx=cx, pnl=True); q["W"] = PL
    if px is not None: t.a["O"][:] = sv
    return q, r
def versus(t, q, r):
    i = t.yr >= 2011; T = i.sum(); s = lambda x: x[i].mean() / x[i].std() * 243 ** .5; g = [((q["ret"] * x[i].std() / q["ret"][i].std() - x)[i]) for x in r]; z = [core.stat(x, t.days) for x in r]
    print(f"   mean weekday {np.mean([a['cagr'] for a in z]):.1f}% (from {min(a['cagr'] for a in z)} to {max(a['cagr'] for a in z)}) Sh {np.mean([a['sharpe'] for a in z]):.2f} fall {np.mean([a['dd'] for a in z]):.0f} | five in one: dSh {s(q['ret']) - np.mean([s(x) for x in r]):+.2f}, t {np.mean([x.mean() / x.std() * T ** .5 for x in g]):.1f} | v five accounts side by side dSh {s(q['ret']) - s(np.mean(r, 0)):+.2f}", flush=True)
def noise(t, seed, rho=.994):
    g = np.random.default_rng(seed); z = np.empty((t.T, t.N), "float32"); z[0] = g.standard_normal(t.N)
    for k in range(1, t.T): z[k] = rho * z[k - 1] + (1 - rho ** 2) ** .5 * g.standard_normal(t.N, dtype="float32")
    return z
def rescore(t, s): t.score = [s, s]; k = A(pd.DataFrame(s).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32")); p = A(core.order(s, t.pool, 15)); t.rk, t.tp = [k, k], [p, p]
if part == "three":
    t = Table("new", ["new_refit"]); i = t.yr >= 2011
    for n, px, cx in (("open", None, 1.), ("2x costs, open", None, 2.), ("day average", t.vw, 1.), ("next close", t.a["C"], 1.)): q, r = n3(t, px=px, cx=cx); show("five in one, " + n, q, t); versus(t, q, r); q0 = q if n == "open" else locals().get("q0")
    pd.DataFrame(dict(date=t.days[i].date, ret=q0["ret"][i].round(8))).to_csv(ME / "data/rebuilt_three_new_refit.csv", index=False)
    for K in (4, 5): _, r = n3(t, K); z = [core.stat(x, t.days) for x in r]; print(f"one weekday, {K} names: mean {np.mean([a['cagr'] for a in z]):.1f}% Sh {np.mean([a['sharpe'] for a in z]):.2f} fall {np.mean([a['dd'] for a in z]):.0f}")
    for b in (.01, .03, .05): show(f"band {b:.0%}", t.account(q0["W"], b, rate=0 * t.rate, cmax=1 / 3 + 1e-9), t, y=False)
    for l in (1, 2): show(f"orders {l} later", t.account(q0["W"], .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, lag=l), t, y=False)
    show("Rp 1bn", t.account(q0["W"], .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cap=1e9), t, y=False); show("Rp 100m, compounding for real", t.account(q0["W"], .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cst=0), t, y=False)
    s = pd.Series(q0["pnl"][i].sum(0), t.names).sort_values(ascending=False); print("best names", {k: round(100 * v) for k, v in s.head(10).items()}, "of", round(100 * s.sum()), "| names", int((s != 0).sum()))
    for n in (5, 10): W = q0["W"].copy(); W[:, np.isin(t.names, s.index[:n])] = 0; show(f"without its best {n} names", t.account(W, .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9), t, y=False)
    d = pd.Series(q0["ret"], t.days)[i]; g = lambda f: 100 * ((1 + d).groupby(d.index.to_period(f)).prod() > 1).mean(); l = pd.read_csv(ME.parent / "idx_books_2/returns_neural_three_five_days.csv", index_col=0, parse_dates=True).iloc[:, 0]; print(f"green {100 * (d[d != 0] > 0).mean():.0f} {g('W'):.0f} {g('M'):.0f}, worst day {100 * d.min():.1f}; daily corr with the lab's file {np.corrcoef(d, l.reindex(d.index).fillna(0))[0, 1]:.3f}")
if part == "seeds":
    for s in "pqrsu":
        t = Table("new", ["new_" + s]); q, r = n3(t); show(f"net set {s}: Neural Three five in one", q, t); versus(t, q, r); B = Book(t); W = B.target(True); R, b, ch = bandrun(t, W); q = t.account(W, b); B1 = Book(t, offs=[0]); o = t.account(B1.target(False), .01); show(f"net set {s}: Vote Book sooner", q, t, y=False); show("      old live book", o, t, y=False)
if part == "luck":
    t = Table("new", ["new_refit"]); show("check: the real book again", t.account(Book(t).target(True), .03), t, y=False); smp = t.a["smp"]; top = t.pool & (smp >= .8); lead = np.asarray(t.D["lead"][:t.T]) & (smp >= .85); tot, tv = [], []
    for k in range(8):
        z = noise(t, k); rescore(t, np.where(t.pool, z, np.nan)); q, _ = n3(t); a = core.stat(q["ret"], t.days); ta = q["turn"][t.yr >= 2011].mean() * 243; rescore(t, np.where(top, z, np.nan)); q, _ = n3(t); c = core.stat(q["ret"], t.days); tc = q["turn"][t.yr >= 2011].mean() * 243; tot.append((a["cagr"], a["sharpe"], c["cagr"], c["sharpe"]))
        t.cand = A(core.order(z, lead, 60)); B = Book(t); W = B.target(True); q = t.account(W, .03); v = core.stat(q["ret"], t.days); tv.append((v["cagr"], v["sharpe"])); print(k, "Three from any stock", tot[-1][:2], "from the strongest fifth", tot[-1][2:], "| Vote Book, random names from the rules' own lists", tv[-1], f"| turnover a year {ta:.0f} {tc:.0f} {q['turn'][t.yr >= 2011].mean() * 243:.1f}, invested {q['inv'][t.yr >= 2011].mean():.2f}", flush=True)
    print("means", np.mean(tot, 0).round(2), np.mean(tv, 0).round(2), "best", np.max(tot, 0), np.max(tv, 0))
if part == "ahead":
    t = Table("new", ["new_refit"]); B = Book(t); W = B.target(True); q, _ = n3(t); W3 = q["W"].copy(); c = t.at("2023-05-02"); g = np.random.default_rng(0); T2 = c + g.permutation(t.T - c); J = g.permutation(t.N)
    t.a = {k: v.copy() for k, v in t.a.items()}; t.m = M(**{k: v.ctypes.data for k, v in t.a.items()}, N=t.N); t.gate = t.gate.copy(); t.rk = [x.copy() for x in t.rk]; t.tp = [x.copy() for x in t.tp]; t.cand = t.cand.copy()
    for v in t.a.values(): v[c:] = v[T2][:, J] if v.ndim == 2 else v[T2]
    t.gate[:, c:] = t.gate[:, T2]
    for x in t.rk + t.tp: x[c:] = x[T2]
    t.cand[c:] = t.cand[T2]; B2 = Book(t); W2 = B2.target(True); q2, _ = n3(t); print("cut", t.days[c].date(), "| largest change of a target before the cut: Vote Book", np.abs(W2 - W)[t.b0:c].max(), "Three", np.abs(q2["W"] - W3)[t.b0:c].max(), "| after it", np.abs(W2 - W)[c:].max().round(2), np.abs(q2["W"] - W3)[c:].max().round(2))
