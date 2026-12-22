"""Random short entries against BTC with the same clock, slots, stop, costs and all funding. Which part of the rule earns?"""
import sys, pickle
from eng import *
kind = sys.argv[1]; n = int(sys.argv[2]); D = load(); rsi, E, rk = pickle.load(open(H / "data/ind.pkl", "rb")); g = np.random.default_rng(7)
hs, js, rs = signals(D["C4"], rsi, E[200], rk); C = D["C4"]; res = []
top = np.repeat(rk <= 40, 6, axis=0)[:len(C)]                    # rank row of the day the 4h bar OPENS in; shifted below to the fill day
top = np.vstack([top[1:], top[-1:]]); ok = top & np.isfinite(C); dn = ok & (C < E[200])
pool = {"sametime": ok, "sametime_below": dn, "anytime_below": dn, "anytime": ok}[kind]
base = pd.Series(hs // 4 - 1); base = base[base < len(C)]
for _ in range(n):
    if kind.startswith("same"):
        cnt = base.value_counts().sort_index(); rows, cols = [], []
        for i, k in cnt.items():
            c = np.flatnonzero(pool[i]); c = g.permutation(c)[:k]; rows += [i] * len(c); cols += list(c)
        i, j = np.array(rows), np.array(cols)
    else:
        a, b = np.nonzero(pool); m = g.random(len(a)) < len(base) / len(a); i, j = a[m], b[m]
    r, t, z = run(D, (4 * (i + 1), j, rk[np.minimum(4 * (i + 1) // 24, len(rk) - 1), j]), btc_fund=True); s = stat(r); res.append((s["sharpe"], s["cagr"], s["dd"], z.mean(), t.ret.mean()))
x = pd.DataFrame(res, columns="sharpe cagr dd slots trade".split()); x.to_csv(H / f"data/luck_{kind}.csv", index=False)
print(kind, x.describe(percentiles=[.05, .5, .95]).loc[["mean", "5%", "95%", "max"]].round(3).to_string(), "\nshare of draws at or above the real 1.22:", (x.sharpe >= 1.22).mean())
