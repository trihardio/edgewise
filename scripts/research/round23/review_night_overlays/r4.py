"""Step 3: what the overlay adds to the whole account, on the portfolio reviewer's corrected accounts and paths (not the lab's simulator). Day half cut by the overlay's margin."""
from acct import *
import warnings; warnings.simplefilter('ignore')
import corr as CR
from corr import CNEW, fix, KEEP, ACC, END
t, d, sc, ch = load(sys.argv[1] if len(sys.argv) > 1 else "given")
R, R2 = fix(Q.panel()), fix(Q.panel(True), True); _, dk, en, dy, on = base(); _, dk2, en2, dy2, _ = base(True)
SIZE = [1.]; O.PLACE["ovl"] = "us"; O.HIND["ovl"] = .5; w0 = Q.wts
def wts2(menu, day, keep):
    f = w0([m for m in menu if m != "ovl"], day, keep)
    def g(*a, **k): w, m = f(*a, **k); w["ovl"] = SIZE[0] * m["us"]; return w, m
    return g if "ovl" in menu else f
Q.wts = wts2; cal = lambda x: pd.Series(x[A16:ZZ], DT[A16:ZZ]).reindex(pd.date_range(DT[A16], DT[ZZ - 1])).fillna(0.)
def put(Z, menu, ov, hv, a, x2=False, small=.5):
    """overlay return and day half with the margin the overlay leaves"""
    D, c = Q.add_day(Z, menu, a, x2, small=small, wd=R); cap, fc, fu = ACC[a]; f = Q.csv(R23 / "review_nq_shares/data" / ("day_mine_x2.csv" if x2 else "day_mine.csv")); f = f.reindex(pd.date_range(f.index[0], END)).fillna(0); k = pd.Series(1., f.index); hv = cal(np.r_[0, hv[:-1]])
    hv = pd.Series(hv).where(pd.Series(hv.index.dayofweek < 5, hv.index)).ffill()
    for y in range(2020, 2027):
        w, m = O.weights(R, max(y, 2022), menu, cap, fc, fu); u = Q.margin(w, m, small); r = ((1 - u - hv.reindex(u.index).fillna(0)) / .3).clip(0, 1); r = r.reindex(pd.date_range(r.index[0], END)).ffill().reindex(f.index).fillna(1.); k[k.index.year == y] = r[k.index.year == y]
    E = D.copy(); E["dayh"] = (f * k).reindex(E.index); E["ovl"] = cal(ov).reindex(E.index); return D, E, c, round(float(k["2022":][k["2022":].index.dayofweek < 5].mean()), 3)
def plan(D, menu):
    T = Q.plan(D, menu, True)
    if "ovl" in D: r = D["ovl"].loc["2016-01-04":END].dropna(); n = len(r) / 365; mu = min(r.mean(), r["2022":].mean()) * 365; five = r.rolling(5).sum(); vol = r["2022":].rolling(5).sum().std() * 73 ** .5; q = mu * n / (n + 2) * .5; b = r.mean() * 365 - 1.75 * five.std() * 73 ** .5 / n ** .5; T.loc["ovl"] = dict(years=n, mean=mu, vol=vol, a=q, b=b, plan=min(q, b))
    return T
def less(T, D, E):
    T = T.copy()
    for n in T.index.drop("bills"): T.loc[n, "plan"] -= (np.log1p(D[n][:END].dropna()).mean() - np.log1p(E[n][:END].dropna()).mean()) * 365
    return T
def eq(x, y, B=2000):
    """gain a year at equal swings since 2022, t from blocks of 42 days"""
    x, y = x["2022":END], y["2022":END]; g = lambda i, j: (np.log1p(i * j.std() / i.std()).mean() - np.log1p(j).mean()) * 365 * 100; o = g(x, y); rng = np.random.default_rng(3); n = len(x); X, Y = x.to_numpy(), y.to_numpy(); s = [g(X[i], Y[i]) for i in (((rng.integers(0, n, (n // 42 + 1, 1)) + np.arange(42)).ravel()[:n] % n) for _ in range(B))]; return f"{o:+.1f} (t {o / np.std(s):.1f})"
PAIR = [True]
def case(nm, accs=("steady", "aggressive", "moonshot"), x2=True, sc=sc, ch=ch, hold=None, **kw):
    out = []
    for a in accs:
        fu = ACC[a][2]; w, m = O.weights(R, 2027, CNEW, *ACC[a]); k = dict(wE=float(w[CNEW[4]] / m["us"]), wD=float(w[CNEW[5]] / m["us"])) | kw; small = kw.get("small", .5); so = kw.get("small_ov") or small
        _, ov, I = account(t, d, sc, ch, dk, en, dy, **k); mg = I["inv"] * (so + .3); D, E, c0, c1 = put(R, CNEW, ov, mg, a, small=small); T1 = plan(E, CNEW); D["ovl"] = E["ovl"]; T0 = plan(D, CNEW); ON = CNEW + ["ovl"]
        SIZE[0] = 0.; B = Q.paths(D, ON if PAIR[0] else CNEW, a, T0, 1, KEEP[a], read="net"); SIZE[0] = 1.; P = Q.paths(E, CNEW + ["ovl"], a, T1, 1, KEEP[a], read="net"); s = f"{nm:30s} {a:10s} base {Q.one(B)} with {Q.one(P)} adds {Q.same_fall(P, B)} | overlay plan {100*T1.plan['ovl']:.2f}% day half plan {100*T0.plan['dayh']:.2f} -> {100*T1.plan['dayh']:.2f}, size {c0[1]} -> {c1}"
        s += " | tested " + eq(Q.chain(E, CNEW + ["ovl"], a, 1, KEEP[a]), Q.chain(D, CNEW, a, 1, KEEP[a]))
        if x2:
            _, ov2, I2 = account(t, d, sc, ch, dk2, en2, dy2, cost=2., **k); D2, E2, _, _ = put(R2, CNEW, ov2, I2["inv"] * (so + .3), a, True, small)
            D2["ovl"] = E2["ovl"]; SIZE[0] = 0.; B2 = Q.paths(D, ON, a, less(T0, D, D2), 1, KEEP[a], read="net"); SIZE[0] = 1.; P2 = Q.paths(E, CNEW + ["ovl"], a, less(T1, E, E2), 1, KEEP[a], read="net"); s += f" | 2x base {Q.one(B2)} adds {Q.same_fall(P2, B2)}"
        print(s, flush=True); out.append(P.yr.mean())
if __name__ == "__main__":
    case("a third, careful"); case("a third, table costs", ("steady", "aggressive"), auc=None); case("small companies 100% margin", ("steady", "aggressive"), small=1.)
