"""Neural Three: my own slot books (ranked list, K names, look every E sessions, keep to M x K), their mean plan, and one account."""
import sys, time
from acct import *
O, F, AD, TK, V20 = (X[k].astype(float) for k in ("O", "F", "adj", "tk", "v20")); TR, NB, NS, POOL = (X[k].astype(bool) for k in ("tr", "nobuy", "nosell", "pool")); w0 = int(np.argmax(yr >= 2010)); Z = 0 * rf
def ranks(tag, top=60):
    s = np.load(ME / f"data/score_{tag}.npy"); s = np.where(POOL & np.isfinite(s), s, -np.inf); o = np.argsort(-s, axis=1, kind="stable")[:, :top]; ok = np.take_along_axis(s, o, 1) > -np.inf; return [list(a[b]) for a, b in zip(o, ok)]
def book(rk, K, E, off, M=4, cx=1., plan=None, w=1.):
    q, sell, cash, eq, ret, pend, idle = {}, set(), 1., 1., np.zeros(T), [], {}
    for t in range(w0, T):
        e = eq
        for j in list(sell):          # sells of the last look, retried while the name is locked
            if TR[t, j] and not NS[t, j]: cash += q.pop(j) * (O[t, j] - cx * TK[t, j]) * (1 - .0025 * cx); sell.discard(j)
        for j, amt in pend:
            if not TR[t, j] or NB[t, j]: continue
            p = O[t, j] + cx * TK[t, j]; lot = 100 * p / AD[t, j] * eq / 1e8; x = np.floor(min(amt, cash / (1 + .0015 * cx)) / lot + 1e-9) * lot
            if x > 0: q[j] = x / p; cash -= x * (1 + .0015 * cx)
        pend = []; 
        for j in list(q):
            idle[j] = 0 if TR[t, j] else idle.get(j, 0) + 1
            if idle[j] >= 60: cash += .5 * q.pop(j) * F[t, j]; sell.discard(j)
        eq = cash + sum(n * F[t, j] for j, n in q.items()); ret[t] = eq / e - 1
        if (t - w0) % E == off:
            best = rk[t]; keep = set(best[:M * K]); sell = {j for j in q if j not in keep}; room = K - len(q) + len(sell); free = cash + sum(q[j] * F[t, j] for j in sell) * .9975
            for j in [j for j in best[:K] if j not in q][:room]:
                a = max(min(eq / K, .05 * V20[t, j] * eq / 1e8, free), 0); pend.append((j, a)); free -= a
        if plan is not None:
            for j, n in q.items():
                if j not in sell: plan[t, j] += w * n * F[t, j] / eq
            for j, a in pend: plan[t, j] += w * a / eq
    return ret
def plan(rk, V, cx=1., offs=None):
    P = np.zeros((T, N)); 
    for K, E, M in V:
        oo = range(E) if offs is None else offs
        for o in oo: book(rk, K, E, o, M, cx, P, 1 / len(V) / len(oo))
    return P
LIVE = [(3, 5, 4)]; SIX = [(K, E, 4) for K in (3, 4, 5) for E in (5, 10)]; CAP = 1 / 3 + 1e-9
def acc(W, B, mode, **k): return acct(W, B, mode, rate=Z, cmax=CAP, **k)
def line(n, o): s = stat(o["ret"]); print(f"{n:34} {s['cagr']:5} Sh {s['sharpe']:.2f} DD {s['dd']:4} ex1 {s['ex1']} ex2 {s['ex2']} t/o {o['turn'][i0].mean()*243:.1f} cost {100*o['cost'][i0].mean()*243:.1f}", flush=True); return s
def eq_(n, o): a = n[i0] * o[i0].std() / n[i0].std(); y = yr[i0]; b = o[i0]; c = lambda v: np.prod(1 + v) ** (243 / len(v)) - 1; return f"comp. gain {100*(c(a)-c(b)):+.1f}, {sum(np.prod(1+a[y==Y])>np.prod(1+b[y==Y]) for Y in range(2011,2027))}/16"
if __name__ == "__main__":
    tag = sys.argv[1]; rk = ranks(tag)
    for cx in ((1., 2.) if tag == "refit" else (1.,)):
        t0 = time.time(); Pl, P6 = plan(rk, LIVE, cx), plan(rk, SIX, cx); np.save(ME / f"data/N1_{tag}_{cx:.0f}.npy", Pl.astype("float32")); np.save(ME / f"data/N6_{tag}_{cx:.0f}.npy", P6.astype("float32")); print("s", round(time.time() - t0))
        o, n = acc(Pl, .02, 0, cx=cx), acc(P6, .04, 1, cx=cx); print(line(f"{tag} live x{cx:.0f}", o)["years"]); print(line(f"{tag} six, 4% edge x{cx:.0f}", n)["years"]); print("  ", diff(n["ret"], o["ret"]), eq_(n["ret"], o["ret"])); line("   live targets, 4% edge", acc(Pl, .04, 1, cx=cx)); line("   six, 2% to target", acc(P6, .02, 0, cx=cx))
