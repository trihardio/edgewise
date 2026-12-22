"""Hedge chosen each January too, and random-day entries in the same coins."""
from a3 import *
H4 = {"mix": mix, "btc": btc, "alt": alt, "none": None}; R4 = {}
if not (H / "data/grid4.pkl").exists():
    for g in res:
        t = trades(pick(c, g[0], g[1], g[2], g[4]), **EX[g[3]])
        for n, x in H4.items(): R4[g + (n,)] = book(t, x)[0].astype(np.float32)
    pickle.dump(R4, open(H / "data/grid4.pkl", "wb"))
R4 = pickle.load(open(H / "data/grid4.pkl", "rb"))
r, k = roll(R4); r = r.tz_localize(None); p("hedge chosen too", r); print([x[1][-1] for x in k])
for n in H4:
    z, _ = roll({a: b for a, b in R4.items() if a[-1] == n}); p("only " + n, z.tz_localize(None))
rng = np.random.default_rng(0); S = []
def rnd(s, g):
    a = c[(c.age >= g[0][0]) & (c.age <= g[0][1]) & (c.qv14 > 3e5) & (c.day > 5)]
    if g[4]: a = a[lead()[a.k.to_numpy()] <= 1]
    a = a.sample(len(s), random_state=int(rng.integers(1 << 30))).copy(); a["d"] = a.hh5.clip(upper=.6) if g[2] == "hh5" else (g[2] * a.vol).clip(.05, .6); return a
for i in range(20):
    out, memo = [], {}
    for Y, g in pk:
        if g not in memo: memo[g] = book(trades(rnd(pick(c, g[0], g[1], g[2], g[4]), g), **EX[g[3]]), mix)[0]
        out.append(memo[g][str(Y)])
    s = stats(pd.concat(out)); S.append((float(s["cagr"]), float(s["sharpe"])))
S = np.array(S); print("random days in new coins: cagr mean/max", S.mean(0).round(2), S.max(0))
x = chain()[0].to_numpy(); n = len(x); B = []
for i in range(2000):
    st = rng.integers(0, n, n // 20 + 1); ix = (st[:, None] + np.arange(20)).ravel()[:n] % n; y = x[ix]; B.append((y.mean() / y.std() * 365 ** .5, np.prod(1 + y) ** (365.25 / n) - 1))
print("bootstrap 5/50/95 sharpe, cagr", np.percentile(np.array(B), [5, 50, 95], axis=0).round(2).tolist())
