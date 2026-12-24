"""The pick book as it would be traded: each day at 04:00 UTC a new slice (1/h of the account) buys the best n coins and shorts the worst n, half the slice a side, each trade with its own
range-based stop and target, closed after h days at the latest. Entries and time exits of one coin are netted; stops and targets fill where the hour bars say (walk.py).
f1_book.py            every version, daily returns -> data/f1.parquet
Import `run` for one version (cost multiple, delay, ban on or off)."""
import itertools

from rank import *
from ranges import SG, level
from sim import F4, P4, P4F
from walk import walk

ENTRY = np.load(H / "data/fwd.npz")["entry"]
A0, END = days.get_loc(pd.Timestamp("2021-08-01")), days.get_loc(pd.Timestamp("2026-12-20"))


def events(sc, nmax=10, ban=BAN):
    """Best and worst nmax of every day: day, coin, side, place (1 = best)."""
    o = []
    m = np.isfinite(sc).sum(1, keepdims=True) >= 30
    for s, x in ((1, np.where(ban, np.nan, sc) if ban is not None else sc), (-1, sc)):
        r = pd.DataFrame(np.where(np.isfinite(SG), x, np.nan)).rank(axis=1, ascending=s < 0, method="first").to_numpy()
        d, i = np.nonzero((r <= nmax) & m)
        o.append(pd.DataFrame(dict(d=d, i=i, side=s, place=r[d, i].astype(int))))
    e = pd.concat(o, ignore_index=True)
    e = e[(e.d >= A0) & (e.d < END) & np.isfinite(ENTRY[e.d, e.i])]  # traded in the hour of the fill
    return e.reset_index(drop=True)


def trades(e, stop, target, h, cost=1.):
    """Walk every pick. stop, target: share of coin-weeks that did not touch the level, or None."""
    S, G = np.full(len(e), np.inf), np.full(len(e), np.inf)
    for s in (1, -1):
        k = (e.side == s).to_numpy()
        d, i = e.d.to_numpy()[k], e.i.to_numpy()[k]
        if stop:
            S[k] = level(d, i, s, "stop", stop, h)
        if target:
            G[k] = np.minimum(level(d, i, s, "target", target, h), .95 if s < 0 else 99)
    w = walk(e.d, e.i, e.side, S, G, h, cost)
    return e.assign(S=S, G=G, net=w.net.to_numpy(), why=w.why.to_numpy(), hours=w.hours.to_numpy())


def account(t, n, h, size="equal", cost=1.):
    """Daily returns of the account from the walked trades."""
    t = t[t.place <= n]
    d, i, s = t.d.to_numpy(), t.i.to_numpy(), t.side.to_numpy()
    w = np.ones(len(t)) if size == "equal" else 1 / np.clip(SG[d, i], .05, None)
    tot = pd.Series(w).groupby([d, s]).transform("sum").to_numpy()
    w = w / tot / 2  # half the slice a side
    k = [(t.why.to_numpy() == 1) | (t.why.to_numpy() == 2)][0]
    hr, side_c = t.hours.to_numpy(), SIDE[i]
    # gross result of a trade that left at its stop or target: net + both costs + funding is in walk; here funding is charged daily, so take the price move back out
    px0 = P4[d + 1, i]
    E, out, by = 1., np.zeros(len(days)), {}
    for a, x in t.groupby("d").indices.items():
        by[a] = x
    held = {}  # day opened -> (rows, units)
    U = np.zeros(len(coins))
    exitday = np.where(k, (hr - 1) // 24, 10 ** 6)  # whole days after the entry in which it left
    fsum = np.zeros(len(t))
    for day in range(A0 + 1, END + 1):  # from 04:00 of `day` to 04:00 of the next
        px, nx = P4F[day], np.where(np.isfinite(P4F[day + 1]), P4F[day + 1], P4F[day])
        E0, pnl = E, 0.
        new = np.zeros(len(coins))
        gone = [a for a in held if day - a - 1 >= h]
        for a in gone:
            del held[a]
        if day - 1 in by:
            r = by[day - 1]
            held[day - 1] = (r, s[r] * w[r] * E0 / h / px0[r])
        for a, (r, u) in held.items():
            age = day - a - 1
            live = exitday[r] >= age
            np.add.at(new, i[r[live]], u[live])
        trade = np.abs(new - U) * px * SIDE * cost
        pnl -= np.nansum(trade)
        U = new.copy()
        for a, (r, u) in held.items():
            age = day - a - 1
            z = exitday[r] >= age
            r1, u1 = r[z], u[z]
            leave = exitday[r1] == age
            c = i[r1]
            m = u1 * (nx[c] - px[c]) - u1 * px[c] * F4[day, c]
            if leave.any():
                q, uq, cq = r1[leave], u1[leave], c[leave]
                ex = t.exit_px.to_numpy()[q]
                fr = np.clip((hr[q] - 24 * age) / 24, 0, 1)
                m[leave] = uq * (ex - px[cq]) - uq * px[cq] * F4[day, cq] * fr - np.abs(uq) * ex * SIDE[cq] * cost
                np.add.at(U, cq, -uq)
            pnl += np.nansum(m)
        E += pnl
        out[day] = pnl / E0
        if E <= 0:
            out[day:] = -1
            break
    return pd.Series(out, days).iloc[A0 + 1:END + 1]


def with_exit(t):
    """The fill price of trades that left at a stop or a target, worked back from the walk's net result."""
    d, i, s = t.d.to_numpy(), t.i.to_numpy(), t.side.to_numpy()
    fc = np.zeros(len(t))
    from walk import _T0, _f
    for c in np.unique(i):
        r = coins.iloc[c]
        cf = np.r_[0, np.cumsum(np.asarray(_f[r.a:r.b, 5]), dtype="float64")]
        k = np.flatnonzero(i == c)
        a = (_T0 - r.t0) // 3600 + d[k] * 24 + FILL
        fc[k] = cf[np.minimum(a + t.hours.to_numpy()[k], len(cf) - 1)] - cf[a]
    gross = t.net.to_numpy() + s * fc + 2 * SIDE[i]
    return t.assign(exit_px=P4[d + 1, i] * (1 + s * gross))


SCORES = {k: COMBOS[k] for k in ("flow+floww", "floww", "flow", "tk", "oi+tk", "flow+lean")}
STOPS, TARGETS, HOLDS, NS, SIZES = (None, .95, .98), (None, .9, .95), (7, 14), (5, 10), ("equal", "range")


def run(name="flow+floww", n=10, h=7, stop=None, target=None, size="equal", cost=1., ban=BAN, top=200, late=0, sc=None):
    sc = combined(COMBOS[name], TOP[top]) if sc is None else sc
    if late:
        sc = np.vstack([np.full((late, sc.shape[1]), np.nan, "float32"), sc[:-late]])
    t = with_exit(trades(events(sc, n, ban), stop, target, h).query("why >= 0"))
    return account(t, n, h, size, cost), t


if __name__ == "__main__":
    from sim import book, picks
    sc = combined(COMBOS["flow+floww"], TOP[200])
    a, b = run()[0], book(picks(sc, 10, ban=BAN), 7)
    print("check against sim.py without stops:", st(a["2022":])["cagr"], st(b["2022":])["cagr"], "corr", round(float(np.corrcoef(a["2022":], b["2022":-1] if len(b["2022":]) != len(a["2022":]) else b["2022":])[0, 1]), 4), flush=True)
    R = {}
    for nm, names in SCORES.items():
        e = events(combined(names, TOP[200]), 10)
        for s, g, h in itertools.product(STOPS, TARGETS, HOLDS):
            t = with_exit(trades(e, s, g, h).query("why >= 0"))
            for n, z in itertools.product(NS, SIZES):
                R[f"{nm}|{s}|{g}|{h}|{n}|{z}"] = account(t, n, h, z)
        q = pd.DataFrame({k: v for k, v in R.items() if k.startswith(nm + "|")})["2022":]
        print(nm, "median Sharpe", round(float((q.mean() / q.std()).median() * 365 ** .5), 2), "best", q.columns[(q.mean() / q.std()).argmax()], flush=True)
        pd.DataFrame(R).to_parquet(H / "data/f1.parquet")
