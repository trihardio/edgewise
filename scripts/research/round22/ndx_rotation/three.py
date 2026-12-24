"""Why three names? The six-month strength family by number of names, against random names of the same count, and random names of the same volatility. Then: which names and years made it."""
from sim import *
import collections
SC = {k: rk(k) for k in ("r126", "r126_21", "rm126", "sr126", "r189_21", "r252_21", "r63")}; rng = np.random.default_rng(5); off = range(0, 21, 4); A, B, C_ = span(2011, 2018), span(2019, 2026), span(2011, 2026)
print("names", *range(1, 11)); 
for k, S in SC.items():
    o = [stats(run(S, N, 21, keep=2 * N, offs=off), *C_) for N in range(1, 11)]; oa = [stats(run(S, N, 21, keep=2 * N, offs=off), *A)["alpha"] for N in range(1, 11)]
    print(f"{k:8s} alpha", *[f"{x['alpha']:6.1f}" for x in o], "| t", *[f"{x['t']:4.1f}" for x in o], "| cagr", *[f"{x['cagr']:3.0f}" for x in o], "| alpha 11-18", *[f"{x:5.1f}" for x in oa], flush=True)
log("names from 1 to 10", 70, "7 strength measures x 10 counts, monthly, keep to twice the count", "see NOTES")
# null: names drawn at random and held as long as the real ones (score = slow random walk), all members or only the most volatile fifth
z0 = rng.standard_normal((T, K)); W0 = []
def rnd(seed, vol): r = np.random.default_rng(seed); e = r.standard_normal((T // 21 + 2, K)); a = np.zeros_like(e); a[0] = e[0]; [a.__setitem__(i, .8 * a[i - 1] + .6 * e[i]) for i in range(1, len(a))]; s = np.repeat(a, 21, 0)[:T]; return np.where(rk("vol126" if False else "vol63") > .6, s, np.nan) if vol else s
S = SC["r126"]; r3 = run(S, 3, 21, keep=6, offs=off); print("turnover of the real one", round(run.turn, 1)); real = stats(r3, *C_)
for vol in (False, True):
    v = [stats(run(rnd(100 + i, vol), 3, 21, keep=6, offs=range(0, 21, 10)), *C_) for i in range(60)]; al = np.array([x["alpha"] for x in v]); cg = np.array([x["cagr"] for x in v]); print("random 3", "most volatile fifth" if vol else "any", "turnover", round(run.turn, 1), "alpha mean %.1f sd %.1f max %.1f" % (al.mean(), al.std(), al.max()), "cagr mean %.1f max %.1f" % (cg.mean(), cg.max()), "real alpha %.1f cagr %.1f" % (real["alpha"], real["cagr"]), flush=True)
log("random three names", 0, "60 draws, any member and the most volatile fifth", "luck check, not counted")
p = []; run(S, 3, 21, keep=6, offs=off, picks=p); con = collections.Counter(); yrs = collections.defaultdict(float); days_n = collections.Counter()
for t, o, n, w in p:
    e = min(T - 1, t + 22); g = np.log1p(R[t + 2:e + 1, n] - 0).sum(0) - np.log1p(qqq[t + 2:e + 1]).sum()
    for k, x, ww in zip(n, g, w): con[str(NAME[k])] += 100 * x * ww / len(off); days_n[str(NAME[k])] += 1 / len(off)
print("sum of log gains over QQQ by name (points, average account):", [(k, round(v), round(days_n[k])) for k, v in con.most_common(14)]); print("worst", [(k, round(v), round(days_n[k])) for k, v in con.most_common()[-10:]]); print("total", round(sum(con.values())), "names", len(con)); print("by year", years(r3)); print("QQQ    ", years(qqq))
