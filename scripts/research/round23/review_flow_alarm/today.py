"""Repair of my own first table: today's stop looks at the compounded fall of the account, not at the running sum. Two sets of levels: the listed accounts (Flow and Lean with the list) and the plain ones. With and without the check dates."""
import sys; sys.argv = [sys.argv[0], sys.argv[1], "cost"]
from planned import *
LIST, PLAIN = np.array([.15, .21, .22, .51, .52, .15]), np.array([.20, .26, .22, .51, .52, .15]); dates = (96, 187, 371)
ENDS = np.array([[-9.2, -18.6, -13.8, -35.3, -23.9, -6.1], [-7.5, -17.5, -13.2, -39.4, -25.2, -6.1], [-1.1, -10.5, -8.0, -37.1, -23.3, -2.5]]) / 100


def halt(r, lv):
    e = np.ones((N, 6)); top = np.ones((N, 6)); h = np.ones((N, 6), bool); on = np.ones((N, DAYS + 1, 6), bool)
    for t in range(DAYS): e *= 1 + np.maximum(r[:, t], -1); top = np.maximum(top, e); h &= 1 - e / top <= lv; on[:, t + 1] = h
    return on[:, :DAYS]


def dated(r, on):
    c = np.cumprod(1 + r, 1); o = on.copy()
    for k, d in enumerate(dates): o[:, d:] &= (c[:, d - 1] - 1 > ENDS[k])[:, None]
    return o


res = []
for seed in (1, 2, 3):
    z, hit, mu, u, out = world(seed); A = np.ones((N, DAYS, 6), bool)
    for rate in (0, .1, .2, .3):
        r, dead = returns(z, hit, mu, u, rate); base = account(r, A, out); on = stop(r, 1.25 * SW, .625 * SW); a = account(r, on, out); h1, h2 = halt(r, LIST), halt(r, PLAIN); t1, t2 = account(r, h1, out), account(r, h2, out); d1, da = account(r, dated(r, h1), out), account(r, dated(r, on), out)
        res += [("alarm", rate, seed, add(a, base)), ("today's stop", rate, seed, add(t1, base)), ("today's stop, wider levels of the plain accounts", rate, seed, add(t2, base)), ("alarm over today's stop", rate, seed, add(a, t1)), ("alarm over the wider one", rate, seed, add(a, t2)), ("today's stop + check dates", rate, seed, add(d1, base)), ("alarm over it, both with check dates", rate, seed, add(da, d1)), ("plain growth: never", rate, seed, base[0]), ("plain growth: today's stop", rate, seed, t1[0]), ("plain growth: alarm", rate, seed, a[0]), ("bad-case fall: today's stop", rate, seed, t1[1]), ("bad-case fall: alarm", rate, seed, a[1])]
d = pd.DataFrame(res, columns=["test", "rate", "seed", "v"]); print("coins", fc); print(d.pivot_table(index="test", columns="rate", values="v", sort=False).round(1).to_string()); k = d[d.test == "alarm over today's stop"]; print("spread of seeds", k.groupby("rate").v.agg(lambda v: v.max() - v.min()).round(1).tolist())
