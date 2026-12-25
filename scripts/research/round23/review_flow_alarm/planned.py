"""Planned 3-year paths where books may die: never stopping, the alarm, the stop that runs today, a placebo. My own simulator; inputs from prep.py.
usage: planned.py <coins 1|2> <dead: cost|cash> [swing multiple of the real swing that the line assumes]"""
import sys
from rule import *
fc = int(sys.argv[1]); DEADM = sys.argv[2]; N, DAYS = 4000, 1095
T = pd.read_csv(O / "plan.csv", index_col=0).loc[B]; D = pd.read_parquet(O / "dense.parquet")[B]; q = json.load(open(O / "weights.json"))[f"{fc}_2027"]; w = np.array([q["w"][b] for b in B]); m = q["m"]; pl = np.array([PLACE[b] for b in B]); money = w / np.where(pl == "cr", fc, 1)
SW = T.vol.to_numpy(); PERM = np.array([.20, .26, .22, .51, .52, .15]); CR = np.array([.27, .253, 0, 0, 0, 0]); drag = T.x2.to_numpy(); plan = T.plan.to_numpy()
X = D.to_numpy(np.float32); X = X - X.mean(0); n = len(X); p0 = D.index.get_loc(pd.Timestamp("2020-02-20"))
dead_mean = -drag if DEADM == "cost" else np.where(pl == "cr", 0, .04) - drag


def world(seed):
    g = np.random.default_rng(seed); new = g.random((N, DAYS)) < 1 / 42; new[:, 0] = True; s = g.integers(0, n, (N, DAYS)); at = np.maximum.accumulate(np.where(new, np.arange(DAYS), 0), 1); i = (np.take_along_axis(s, at, 1) + np.arange(DAYS) - at) % n
    hit = g.random((N, DAYS)) < .1 / 365; j = i.copy()
    for a, d in zip(*np.nonzero(hit & (g.random((N, DAYS)) < .5))): k = min(41, DAYS - d); j[a, d:d + k] = p0 + np.arange(k)
    C = np.where(pl[:, None] == pl, .8, .3); np.fill_diagonal(C, 1); mu = plan + (g.standard_normal((N, 6)) @ np.linalg.cholesky(C).T) * SW / np.sqrt(T.years.to_numpy() + 2)
    z = np.empty((N, DAYS, 6), np.float32)
    for b in range(6): z[:, :, b] = X[i if pl[b] == "cr" else j, b]
    return z, hit, mu, g.random((N, 6)), np.where(g.random((N, 2)) < 1 - .985 ** 3, g.integers(0, DAYS, (N, 2)), DAYS + 1)


def returns(z, hit, mu, u, rate, mode="full"):
    """death day of each book from one uniform draw, so a higher rate kills earlier in the same paths"""
    day = np.full((N, 6), 10 ** 6) if rate == 0 else np.log(u) / np.log(1 - rate) * 365; dead = np.arange(DAYS)[None, :, None] >= day[:, None, :]
    if mode == "coins together": dead[:, :, 1] = dead[:, :, 0]
    to = dead_mean if mode != "half" else (plan + dead_mean) / 2
    r = z + np.where(dead, to[None, None], mu[:, None]).astype(np.float32) / 365
    for b in (0, 1): r[:, :, b] = np.where(hit, -CR[b], r[:, :, b])
    return r, dead


def stop(r, line, back, permanent=False, lag=1):
    s = np.zeros((N, 6)); top = np.zeros((N, 6)); h = np.ones((N, 6), bool); on = np.ones((N, DAYS + lag, 6), bool)
    for t in range(DAYS):
        s += r[:, t]; top = np.maximum(top, s); f = top - s; h = np.where(h, f <= line, False if permanent else f < back); on[:, t + lag] = h
    return on[:, :DAYS]


def account(r, on, out, spread=False):
    val = np.ones(N); Wv = np.empty((N, DAYS), np.float32); tot0 = 1 - sum(m.values())
    for y in range(3):
        s = slice(365 * y, 365 * y + 365); tot = np.full((N, 365), tot0)
        for p in ("cr", "id", "us"):
            k = np.nonzero(pl == p)[0]; pr = np.zeros((N, 365))
            for b in k: pr += np.where(on[:, s, b], r[:, s, b] * w[b], money[b] * BILL) / m[p]
            e = m[p] * np.cumprod(1 + np.maximum(pr, -1), 1)
            if p == "cr":
                for c in (0, 1): e *= np.where((out[:, c] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= out[:, c][:, None]), .5, 1)
            tot += e
        Wv[:, s] = val[:, None] * tot; val = Wv[:, s.stop - 1].astype(float)
    top = np.maximum(np.maximum.accumulate(Wv, 1), 1); dd = (1 - Wv / top).max(1); g = np.maximum(val, 1e-9) ** (1 / 3) - 1; return 100 * np.median(g), 100 * np.percentile(dd, 95), 100 * np.median(dd)


def add(a, b): return ((a[0] - 4) / a[1] * b[1] + 4) - b[0]          # points at the bad-case fall of b


if __name__ == "__main__":
    RATES = (0, .1, .2, .3); modes = ["full"] + (["half", "coins together"] if DEADM == "cost" else []); res = []
    for seed in (1, 2, 3):
        z, hit, mu, u, out = world(seed); perm = np.random.default_rng(99 + seed).permutation(N)
        for mode in modes:
            for rate in RATES:
                r, dead = returns(z, hit, mu, u, rate, mode); A = np.ones((N, DAYS, 6), bool); base = account(r, A, out); on = stop(r, 1.25 * SW, .625 * SW)
                rows = dict(never=base, alarm=account(r, on, out), placebo=account(r, on[perm], out), today=account(r, stop(r, PERM, 0, True), out), alarm1=account(r, stop(r, SW, .5 * SW), out), alarm_perm=account(r, stop(r, 1.25 * SW, 0, True), out), lag2=account(r, stop(r, 1.25 * SW, .625 * SW, lag=2), out), knows=account(r, ~dead, out))
                if mode == "full" and seed == 1: print("first-year stops of living books %", rate, [round(100 * float((~on[:, :365, b] & ~dead[:, :365, b]).any(1).mean())) for b in range(6)], "| out %", [round(100 * float((~on[:, :, b]).mean())) for b in range(6)])
                for k, v in rows.items(): res.append((mode, rate, seed, k, *v, add(v, base)))
                del r, on, dead
    d = pd.DataFrame(res, columns=["mode", "rate", "seed", "rule", "yr", "bad", "mid", "added"]); d.to_csv(O / f"planned_{fc}_{DEADM}.csv", index=False)
    for mode in modes:
        k = d[d["mode"] == mode]; print(f"\ncoins {fc}x, dead earns {DEADM}, {mode}\nadded, mean of 3 seeds"); print(k.pivot_table(index="rule", columns="rate", values="added").round(1).to_string()); print("spread of seeds, alarm", k[k.rule == "alarm"].groupby("rate").added.agg(lambda v: v.max() - v.min()).round(1).tolist())
        if mode == "full": print(k.pivot_table(index="rule", columns="rate", values=["yr", "bad"]).round(1).to_string())
