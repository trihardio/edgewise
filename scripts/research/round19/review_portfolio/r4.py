"""Forward paths: own block bootstrap. Which mean, which days, how sure, and a crypto crash day are switched on one at a time."""
from base import *
R = panel()[:END]; N = 6000; D = 1095
H = dict(flow2=.75, listing2=.6, leaders=.6, pyramid=.5, state=.65, nrank=.65, nthree=.5, engineA=.6, cef=.65)          # the lab's judgement, read from its table
CASH = dict(cr=0., id=.013, us=.04)
def lab_mean(n):
    r = R[n].dropna(); T = len(r) / 365; c = CASH[PLACE[n]]; m = min(r.mean(), r["2022":].mean()) * 365; return min(m, c + (m - c) * T / (T + 2) * H[n])
def my_mean(n):
    """Lower of the two means, less 1.75 standard errors: the average luck of noise when one idea in ten is kept."""
    r = R[n].dropna(); T = len(r) / 365; m = min(r.mean(), r["2022":].mean()) * 365; return m - 1.75 * r.std() * (365 / len(r)) ** .5 * 365 ** .5
def paths(menu, f, cap, mean, days="recent", unsure=False, crash=0., fail=.015, seed=3, half=False):
    rng = np.random.default_rng(seed); money, u = alloc(R, 2027, menu, f, cap); b = list(u.index); pl = np.array([PLACE[n] for n in b]); mu = np.array([mean(n) for n in b])
    if half: c = np.array([CASH[p] for p in pl]); mu = np.where(mu > c, c + (mu - c) / 2, mu)
    rec = R["2022":][b].fillna(0).to_numpy(); L = len(rec)
    def blocks(n):
        new = rng.random((N, D)) < 1 / 21; new[:, 0] = True; s = rng.integers(0, n, (N, D)); at = np.maximum.accumulate(np.where(new, np.arange(D), 0), 1); return (np.take_along_axis(s, at, 1) + np.arange(D) - at) % n
    i = blocks(L); X = (rec - rec.mean(0))[i]
    if days == "long":                                                      # IDX and US together from 2011-26 (2011, 2015, March 2020 in), crypto from 2022-26
        lg = R["2011":][b].fillna(0).to_numpy(); j = blocks(len(lg)); o = pl != "cr"; X[:, :, o] = (lg - lg.mean(0))[j][:, :, o]
    T = np.array([len(R[n].dropna()) / 365 for n in b]); vol = np.array([R[n].dropna().std() * 365 ** .5 for n in b]); m = np.tile(mu, (N, 1))
    if unsure: z = rng.standard_normal((N, len(b))) * .7 ** .5 + rng.standard_normal((N, 1)) * .3 ** .5; m = m + z * vol / np.sqrt(T + 2)
    X = X + (m / 365)[:, None, :]; val = np.ones(N); P = np.empty((N, D)); w = np.array([u[n] for n in b])
    hit = rng.random((N, D)) < crash / 365; loss = -(w[b.index("flow2")] * .27 + w[b.index("listing2")] * .46)
    out = np.where(rng.random((N, 2)) < 1 - (1 - fail) ** 3, rng.integers(0, D, (N, 2)), D + 1)
    for y in range(3):
        s = slice(y * 365, (y + 1) * 365); tot = np.zeros((N, 365)) + 1 - money.sum()
        for p in money.index:
            r = np.maximum(X[:, s][:, :, pl == p] @ w[pl == p], -.999)
            if p == "cr" and crash: r = np.where(hit[:, s], loss, r)
            e = money[p] * np.cumprod(1 + r, 1)
            if p == "cr":
                for k in (0, 1): e = e * np.where((out[:, k] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= out[:, k][:, None]), .5, 1.)
            tot += e
        P[:, s] = val[:, None] * tot; val = P[:, s.stop - 1]
    pk = np.maximum(np.maximum.accumulate(P, 1), 1); dd = (1 - P / pk).max(1); g = 100 * (val ** (1 / 3) - 1); q = np.percentile
    return "yr %.1f (%.0f to %.0f) | fall mid %.0f bad %.0f | half %.1f%% | down after 3y %.0f%%" % (*q(g, [50, 5, 95]), *q(100 * dd, [50, 95]), 100 * (dd >= .5).mean(), 100 * (val < 1).mean())
print("planned mean a year, %: lab / mine", {n: (round(100 * lab_mean(n)), round(100 * my_mean(n))) for n in F})
low = lambda n: min(lab_mean(n), my_mean(n))
for a, (menu, f, cap) in ACC.items():
    print("==", a)
    for nm, k in (("lab settings", dict(mean=lab_mean)), ("lab, half wrong", dict(mean=lab_mean, half=True)), ("+ IDX and US days from 2011", dict(mean=lab_mean, days="long")), ("+ edge not known exactly", dict(mean=lab_mean, days="long", unsure=True)),
                  ("+ crypto crash day once in 10 years", dict(mean=lab_mean, days="long", unsure=True, crash=.1)), ("+ once in 5 years", dict(mean=lab_mean, days="long", unsure=True, crash=.2)),
                  ("my luck cut, all of it, once in 10", dict(mean=my_mean, days="long", unsure=True, crash=.1)), ("my cut, once in 5", dict(mean=my_mean, days="long", unsure=True, crash=.2)), ("lab half wrong, all, once in 10", dict(mean=lab_mean, half=True, days="long", unsure=True, crash=.1))):
        print("  %-38s" % nm, paths(menu, f, cap, **k))
    if f > 1: print("  %-38s" % "same mix, crypto at 1x, all, once in 10", paths(menu, 1., cap, lab_mean, "long", True, .1)); print("  %-38s" % "  ... my luck cut", paths(menu, 1., cap, my_mean, "long", True, .1))
print("== moonshot at a smaller crypto size, all on, once in 10")
for f in (1.5, 2.): print("  %.1fx" % f, paths(HOT, f, ACC["moonshot"][2], lab_mean, "long", True, .1))
