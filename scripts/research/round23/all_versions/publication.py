"""Taiwan sales on publication day: the pick of each January among 84 versions (live) against summed positions in one account. Lab's arrays and ranks with the review's repairs (review_monthly_sales/fixlab.py)."""
import sys, os, pickle, inspect
from common import *
RV = RES / "round21/review_monthly_sales"; os.chdir(RV); src = (RV / "fixlab.py").read_text(encoding="utf-8").split("R={v:LS.book")[0]; a0 = sys.argv; sys.argv = ["x", "all"]; exec(src, globals()); sys.argv = a0; stt = st
import common; st, show = common.st, common.show
print("versions", len(VS), "days", d.days[0], d.days[-1], "notices by year", {int(y): int((d.buy[[i for i, m in enumerate(d.months) if m[:4] == str(y)]] > 0).sum()) for y in range(2013, 2027)}, flush=True)
def many(choice, mult=1., fee=.001, tax=.003, acct=None, lot=1000):
    """choice(year) -> versions; each keeps its own names, a place is 1/(K x versions) of the whole account; the account trades the sum. acct: whole lots at that size."""
    T = d.T; ent = set(d.entix[d.entix < T].tolist()); lp = {}; seen = {}; W_ = {}; cash = 1.; nav = np.full(T, np.nan); s0 = int(np.searchsorted(d.days, np.datetime64("2014-12-01"))); last = 1.; od = 0; held = []
    tc = lambda i, t: mult * (fee + LS.tick(d.RO[t, i]) / d.RO[t, i])
    for t in range(s0, T):
        O, C = d.O[t], d.C[t]; vs = choice(int(d.y[t])); V = len(vs); tr = {}
        for v in [v for v in W_ if v not in vs]:                                  # dropped in January: its names go to the first new version, which sells what it does not want
            new_ = [x for x in vs if x not in W_]; z = W_.pop(v)
            if new_: W_[new_[0]] = z
            else:
                tgt_ = W_[vs[0]]
                for i, u in z.items(): tgt_[i] = tgt_.get(i, 0) + u
        for v in vs: W_.setdefault(v, {})
        allw = {i for w in W_.values() for i in w}
        for i in allw:
            if O[i] == O[i]: lp[i] = O[i]; seen[i] = t
        for w in W_.values():
            for i in list(w):
                if t - seen[i] > 60: cash += w.pop(i) * lp[i] * .7
        eq = cash + sum(u * lp[i] for w in W_.values() for i, u in w.items()); av = cash
        rnd = (lambda x, i: x) if acct is None else (lambda x, i: x / eq * acct // (d.RO[t, i] * lot) * lot * d.RO[t, i] * eq / acct)
        for v in vs:
            w, (k, K, p) = W_[v], v; row = o[k][t].tolist(); top = set(i for i in row[:p * K] if i >= 0); g = eq / K / V; even = t in ent
            for i in list(w):
                if i not in top and seen[i] == t and not d.dn[t, i]: x = w.pop(i) * O[i]; tr[i] = tr.get(i, 0) - x; av += x
            if even:
                for i in w:
                    x = w[i] * lp[i]
                    if x > g * 1.02 and seen[i] == t and not d.dn[t, i]: tr[i] = tr.get(i, 0) - (x - g); av += x - g; w[i] = g / O[i]
        for v in vs:
            w, (k, K, p) = W_[v], v; row = o[k][t].tolist(); top = set(i for i in row[:p * K] if i >= 0); g = eq / K / V; even = t in ent
            for i in row:
                if len(w) >= K or i < 0 or i not in top: break
                if i in w or O[i] != O[i] or d.up[t, i]: continue
                x = min(g, av)
                if x < g * .2: break
                x = rnd(x, i)
                if x <= 0: continue
                w[i] = x / O[i]; lp[i] = O[i]; seen[i] = t; av -= x; tr[i] = tr.get(i, 0) + x
            if even:
                for i in w:
                    x = w[i] * lp[i]
                    if x < g * .98 and av > 0 and seen[i] == t and not d.up[t, i]: x = rnd(min(g - x, av), i); av -= x; w[i] += x / O[i]; tr[i] = tr.get(i, 0) + x
        c = sum(abs(x) * tc(i, t) + mult * tax * max(-x, 0) for i, x in tr.items()); cash = av - c; od += sum(abs(x) > 1e-6 for x in tr.values())
        for w in W_.values():
            for i in w:
                if C[i] == C[i]: lp[i] = C[i]
        last_, last = last, cash + sum(u * lp[i] for w in W_.values() for i, u in w.items()); nav[t] = last / last_ - 1; held.append(len({i for w in W_.values() for i in w}))
    s = pd.Series(nav, pd.DatetimeIndex(d.days)).dropna()["2015":]; s.attrs = {"od": od / (T - s0), "n": np.mean(held)}; return s
R = {v: LS.book(d, o[v[0]], v[1], v[2]) for v in VS}; X = cut(R); r, ch = LS.chain(X, d.y, 2015)
v = ("fm", 20, 4); his = pd.Series(R[v], pd.DatetimeIndex(d.days)); m = many(lambda y: [v]); show("check: fm/20/4 mine", m); show("check: lab's book", his["2015":].dropna()); print("corr", round(m.corr(his), 4), flush=True)
def top_(k):
    A = np.array([X[v] for v in VS]); P = {}
    for Y in range(2014, 2027): q = (d.y < max(Y, 2015)) & np.isfinite(A).all(0); P[Y] = [VS[i] for i in np.argsort(-(A[:, q].mean(1) / A[:, q].std(1)), kind="stable")[:k]]
    return P
out = {}
def do(nm, c, k):
    a, b = many(c), many(c, 2.); out[nm] = a; go("tw_publication", nm + f" [{a.attrs['od']:.0f} orders a day, {a.attrs['n']:.0f} names]", k, a, b); return a
P1 = top_(1); live = do("pick each January (live)", lambda y: P1[y], 1); print({y: "/".join(map(str, p[0])) for y, p in P1.items()})
def cmp(r): print("   minus live, t:", *map(float, diff_t(r, live)), flush=True)
for nm, vs in {"all 84": VS, "learned weights, 24 (fm, pos)": [v for v in VS if v[0] in ("fm", "pos")], "4: fm and pos, 20 names, keep 4 and 8": [v for v in VS if v[0] in ("fm", "pos") and v[1] == 20 and v[2] > 2], "20 names, all rest (28)": [v for v in VS if v[1] == 20]}.items(): cmp(do(nm, lambda y: vs, len(vs)))
for k in (3, 5, 10): P = top_(k); cmp(do(f"best {k} each January", lambda y: P[y], k))
P = top_(5); show("whole lots, TWD 3.2m: live", many(lambda y: P1[y], acct=3.2e6)); show("whole lots, TWD 3.2m: best 5", many(lambda y: P[y], acct=3.2e6))
pd.DataFrame(out).to_parquet(H / "data/publication.parquet")
