"""Forward paths, own simulator. Planned returns by the lab's written rule on corrected books, then harder cases."""
from panel import *
from r3w import wt
R = pd.read_parquet(H / "Rc.parquet"); PLACE.update(flowc="cr", leanc="cr"); C6 = ["flowc", "leanc", "vote", "nthree", "engineA", "fasth"]; CASH = .04
HF = dict(flowc=.75, flowv=.75, flow2=.75, leanc=.5, leanv=.5, lean=.5, vote=.5, nthree=.5, engineA=.6, fasth=.5, fast=.5, filing=.5); CAPR = dict(leanc=.21, leanv=.21, lean=.20); CR = dict(flowc=.27, flowv=.27, flow2=.27, leanc=.28, leanv=.28, lean=.28)
def plan(b, X=R):
    r = X[b][:END].dropna(); T = len(r) / 365; m = r.mean() * 365; mu = min(m, r["2022":].mean() * 365); v = r["2022":].rolling(5).sum().std() * 73 ** .5; se = r.rolling(5).sum().std() * 73 ** .5 / T ** .5; c = 0. if PLACE[b] == "cr" else CASH
    return dict(years=T, mean=mu, vol=v, plan=min(c + (mu - c) * T / (T + 2) * HF[b], m - 1.75 * se, CAPR.get(b, 9)))
def blocks(rng, n, shape, L):
    o = np.empty(shape, np.int32); s = rng.integers(0, n, shape); new = rng.random(shape) < 1 / L; cur = s[:, 0]
    for t in range(shape[1]): cur = np.where(new[:, t], s[:, t], (cur + 1) % n) if t else cur; o[:, t] = cur
    return o
def dense(X, names, seed=3):             # crypto before 2022 borrows joint blocks of July 2024 on; Lean's first gap from its own days
    rng = np.random.default_rng(seed); D = X.loc["2016-01-01":END, names].copy(); cr = [n for n in names if PLACE[n] == "cr"]; q = D.loc["2024-07-01":, cr].fillna(0).to_numpy(); old = D.index < "2022-01-01"; D.loc[old, cr] = q[blocks(rng, len(q), (1, old.sum()), 21)[0]]
    for n in cr:
        k = D[n].isna().to_numpy()
        if k.any(): own = X[n][:END].dropna().to_numpy(); D.loc[k, n] = own[blocks(rng, len(own), (1, k.sum()), 21)[0]]
    return D.fillna(0)
def sim(D, T, w, m, fu, crash=.1, joint=.5, march=False, fail=.015, twin=.8, gap=1., half=False, N=8000, seed=11, L=42):
    rng = np.random.default_rng(seed); days = 1095; b = list(w.index); pl = np.array([PLACE[n] for n in b]); x = D[b].to_numpy(np.float32); x = x - x.mean(0); i = blocks(rng, len(x), (N, days), L); hit = rng.random((N, days)) < crash / 365; j = i.copy(); p0 = D.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, t in zip(*np.nonzero(hit & (rng.random((N, days)) < joint))): k = min(41, days - t); j[a, t:t + k] = p0 + np.arange(k)
    if march: hit |= (i == D.index.get_loc(pd.Timestamp("2020-03-12"))) & (i == j)          # a March 2020 drawn by chance; joint crashes already had their crypto day
    p = np.array([T[n]["plan"] for n in b]); c0 = np.where(pl == "cr", 0, CASH); p = np.where(p > c0, c0 + (p - c0) / 2, p) if half else p; sd = np.array([T[n]["vol"] / np.sqrt(T[n]["years"] + 2) for n in b])
    C = np.where(pl[:, None] == pl, twin, .3); np.fill_diagonal(C, 1); mu = p + rng.multivariate_normal(np.zeros(len(b)), C, N) * sd
    loss = min(1., gap * sum(w[n] * CR[n] for n in b if PLACE[n] == "cr") / m["cr"]); P = {}
    for q in ("cr", "id", "us"):
        o = pl == q; u = (w.to_numpy()[o] / m[q]).astype(np.float32); r = (x[:, o] @ u)[i if q == "cr" else j] + ((mu[:, o] @ u) / 365)[:, None].astype(np.float32) - (.055 * (fu - 1) / 365 if q == "us" else 0)
        if q == "cr": r = np.where(hit, -loss, r).astype(np.float32); z = rng.random((N, 2)) < 1 - (1 - fail) ** 3; dead = np.where(z, rng.integers(0, days, (N, 2)), 9999)
        P[q] = np.maximum(r, -1)
    eq = np.empty((N, days), np.float32); val = np.ones(N, np.float32); dd = np.zeros(N); peak = np.ones(N)
    for t in range(days):
        if t % 365 == 0: h = {q: val * m[q] for q in P}; cash = val * (1 - m.sum())
        for q in P: h[q] = h[q] * (1 + P[q][:, t])
        for k in (0, 1): h["cr"] = np.where(dead[:, k] == t, h["cr"] * .5, h["cr"])
        val = cash + sum(h.values()); eq[:, t] = val; peak = np.maximum(peak, val); dd = np.maximum(dd, 1 - val / peak)
    g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1); Q = lambda v, a: float(np.percentile(v, a).round(1)); return dict(yr=Q(g, 50), lo=Q(g, 5), hi=Q(g, 95), dd=Q(100 * dd, 50), bad=Q(100 * dd, 95), half=round(100 * float((dd >= .5).mean()), 1), down=round(100 * float((val < 1).mean()), 1), crash=round(100 * loss * m["cr"], 1))
def nobest(n):
    q = R[[n]][:END].dropna(); y = q[n]["2022":].groupby(q["2022":].index.year).sum().idxmax(); return q[q.index.year != y]
if __name__ == "__main__":
    F6v = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]; T = {n: plan(n) for n in HF}; print("plans", {n: round(100 * v["plan"], 1) for n, v in T.items()}); s = lambda d, *k: " ".join(str(d[q]) for q in (k or d))
    names = F6v[:2] + C6 + ["fast"]; D = dense(R, names); D["fasth_none"] = D["fast"]
    for a, (_, cap, fc, fu) in ACC.items():
        w0, m0 = weights(R, 2027, F6v, cap, fc, fu); w, m = wt(R, 2027, C6, cap, fc, fu); f = ("yr", "bad", "half", "down"); go = lambda t=T, d=D, **k: s(sim(d, t, w, m, fu, **k), *f); print(f"\n== {a}: yr lo hi dd bad half down crash")
        print(" lab's books", s(sim(D, T, w0, m0, fu))); print(" CORRECTED lists, lab's assumptions", s(sim(D, T, w, m, fu))); print(" seeds", [go(seed=k) for k in (1, 2, 3)])
        print(" March 2020 also hits crypto, about as many crypto crashes (.02 a year besides)", s(sim(D, T, w, m, fu, march=True, crash=.02))); print(" same, on top of the lab's crashes", s(sim(D, T, w, m, fu, march=True)))
        t1 = T | dict(fasth=T["fast"]); t2 = T | dict(fasth=T["filing"]); t3 = T | dict(flowc=T["flowc"] | dict(plan=0.)); t4 = {n: T[n] | dict(plan=min(T[n]["plan"], plan(n, nobest(n))["plan"])) for n in C6}
        for nm, kw in {"half the edge": dict(half=True), "crash every 5 years": dict(crash=.2), "every crash joint": dict(joint=1.), "crypto gap 1.5x deeper": dict(gap=1.5), "hedge does nothing": dict(t=t1, d=D.assign(fasth=D.fast)), "Filing Drift at the old plan": dict(t=t2), "Flow earns nothing": dict(t=t3), "each plan without its best year": dict(t=t4)}.items(): print("  ", nm, go(**kw), flush=True)
        if a == "moonshot":
            for c, u in ((2.25, 1.), (2., 1.5), (1.75, 1.5)): w, m = wt(R, 2027, C6, cap, c, u); print("   crypto", c, "US", u, s(sim(D, T, w, m, u), *f), "| March linked", s(sim(D, T, w, m, u, march=True), *f))
