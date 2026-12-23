"""Does evolution beat plain random search? For each year apart: start from one bag of 3,000 random formulas, breed 4 generations of 500 from the best 150 spread-out ones, judged only on weeks before that year.
Then pick and trade that year as usual. evo.py tag lo [copy]: with copy = r the whole thing runs on shuffled copy r."""
import sys; tag_, lo = sys.argv[1], int(sys.argv[2]); NUL = int(sys.argv[3]) if len(sys.argv) > 3 else None; sys.argv = [sys.argv[0], tag_]
from s5 import *
from ens import slow as _s
F0 = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb"))[lo:lo + 3000]; P = Panel(R=10, seed=99); G0, C0 = (G if NUL is None else N[:, NUL])[lo:lo + 3000], C[lo:lo + 3000]
if NUL is None: P.R = 0; P.c.R = 0
else: P.perm = np.ascontiguousarray(P.perm[NUL:NUL + 1]); P.c.perm = ptr(P.perm); P.R = 1; P.c.R = 1
g = np.random.default_rng(7); TS1 = {O[k] for k in "MEAN STD DELTA ZS TSR EWM AMAX AMIN SKEW MAXR MINR".split()}; TS2 = {O["CORR"], O["BETA"]}; BIN = {O[k] for k in ("ADD", "SUB", "MUL", "GATE")}; TWO = BIN | TS2 | {O["SPICK"]}; TT = Grammar(P, 1).t; DD = Grammar.D
kind = lambda op: "T" if op == 0 else "S" if op in TS1 | TS2 else "X"  # noqa: E731
def spans(p):
    st, sp = [], []
    for i, (op, a, b) in enumerate(p):
        if op == 0: s = i
        elif op in TWO: st.pop(); s = st.pop()
        else: s = st.pop()
        st.append(s); sp.append((s, i))
    return sp
def cross(f, h):
    p, q = f[0], h[0]; a, b = spans(p), spans(q); s, e = a[g.integers(len(a))]; k = kind(p[e][0]); c = [x for x in b if kind(q[x[1]][0]) == k]
    if not c: return mutate(f)
    u, v = c[g.integers(len(c))]; return (p[:s] + q[u:v + 1] + p[e + 1:], f[1], f[2], f[3] if g.random() < .5 else h[3])
def mutate(f):
    p, m, kk, H = list(f[0]), *f[1:]
    for _ in range(g.integers(1, 3)):
        i = int(g.integers(len(p) + 1))
        if i == len(p): H = int(g.choice((3, 7, 14, 28))); continue
        op, a, b = p[i]
        if op == 0: p[i] = (0, int(g.choice(TT)), 0)
        elif op in TS1: p[i] = (int(g.choice(sorted(TS1))) if g.random() < .4 else op, int(g.choice(DD)), 0)
        elif op in TS2: p[i] = (op, int(g.choice([d for d in DD if d >= 7])), 0)
        elif op in BIN: p[i] = (int(g.choice(sorted(BIN))), 0, 0)
        elif op in (O["SOFF"], O["SFLIP"], O["SPICK"]): p[i] = (op, int(g.integers(len(P.states))), int(g.integers(2)) if op == O["SOFF"] else 0)
    return (p, m, kk, H)
def wk_(F):
    a, c, r = P.many(F); return weekly(np.nan_to_num(a) * 100) if NUL is None else r[:, 0] * 100, weekly(np.nan_to_num(c) * 100)
F, Gs, Cs, base, YR, t0 = list(F0), [G0], [C0], len(F0), {}, time.time(); seen = {str(f) for f in F0}
for y in range(Y0, 2027):
    e = yb[y]; ix = list(range(base)); mine = []
    for gen in range(4):
        GG, CC = np.concatenate(Gs), np.concatenate(Cs); k, w = divf(GG[ix], CC[ix], e, 150, .2, .7); par = [F[ix[i]] for i in k]; ch = []
        while len(ch) < 500:
            f = par[int(len(par) * g.random() ** 2)]; f = cross(f, par[g.integers(len(par))]) if g.random() < .5 else mutate(f)
            if str(f) in seen or len(f[0]) > 40: continue
            seen.add(str(f)); ch.append(f)
        a, c = wk_(ch); ix += range(len(F), len(F) + 500); F += ch; Gs.append(a); Cs.append(c)
    YR[y] = np.array(ix); GG = np.concatenate(Gs); s = sh(np.sign(GG[YR[y], s0:e].mean(1))[:, None] * GG[YR[y], s0:e]); o = sh(np.sign(GG[YR[y], s0:e].mean(1))[:, None] * GG[YR[y], e:yb[y + 1]]); q = np.argsort(-s[:base])[:100]; r = base + np.argsort(-s[base:])[:100]
    print(y, round(time.time() - t0), "best 100 before / the next year, free: random", s[q].mean().round(2), o[q].mean().round(2), "bred", s[r].mean().round(2), o[r].mean().round(2), flush=True)
GG, CC = np.concatenate(Gs), np.concatenate(Cs)
def coef(K, bred):
    cf = np.zeros((len(F), P.T), np.float32)
    for y in range(Y0, 2027): ix = YR[y] if bred else np.arange(base); k, w = divf(GG[ix], CC[ix], yb[y], K, .2); a, b = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")) - 1; cf[ix[k], a:b if y < 2026 else P.T] = w[:, None]
    return cf
for bred in (True, False):
    W3 = P.books(F, np.stack([coef(K, bred) for K in (40, 100, 300)])); M = sum(W / np.abs(W).sum(1)[np.abs(W).sum(1) > 0].mean() / 3 for W in W3); x = P.pnl(slow(M, 5))[0] if NUL is None else P.null_pnl(slow(M, 5), 0); log("evo", f"{'bred' if bred else 'random'} {tag} {lo} {'' if NUL is None else f'shuffled {NUL}'}", x)
    if bred and NUL is None: np.save(ME / f"data/evo_{tag}_{lo}.npy", M.astype(np.float32))
