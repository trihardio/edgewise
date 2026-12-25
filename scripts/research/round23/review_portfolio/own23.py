"""Reviewer's code for the round 23 accounts. Imports nothing from the lab's simulator; reads its return files and the reviewers' files.
Weights, yearly chain and plan rule are the round 22 reviewer's (round22/review_portfolio/own.py, separate from the lab's). The three-year paths, the day half, the bills and the margin rule are written here."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R23 = ME.parent; RS = R23.parent; sys.path.insert(0, str(RS / "round22/review_portfolio"))
import own as O
from own import END, CASH, FIN, cal, csv, stats, green, runs
PF = R23 / "portfolio"; ROOT = ME.parents[3]
OLD = ["f_old", "l_old", "v_old", "t_old", "engineA", "fd_old"]; NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]
KEEP = dict(steady=.5, aggressive=.6, moonshot=.7); ACC = O.ACC
b_ = pd.read_csv(ROOT / "data/cache/learn/fundamentals/fred-DTB3.csv"); BILL = pd.Series(pd.to_numeric(b_.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(b_.iloc[:, 0])).dropna() / 36500
sh = pd.read_csv(R23 / "review_crash_guard/data/shock.csv", parse_dates=["day"]); sh = sh[(sh.book == "live") & (sh.day >= "2024-01-01")]
SH = {k: sh[k].to_numpy() for k in ("added", "net", "gross")}
for n in ("f_old", "f_gap", "f_net", "f_chain", "flowc"): O.PLACE[n], O.HIND[n], O.LOSS[n], O.STAND[n] = "cr", .75, .27, "flow1"
for n in ("l_old", "l_gap", "l_net", "l_chain", "lean_two"): O.PLACE[n], O.HIND[n], O.LOSS[n], O.STAND[n], O.SAYS[n] = "cr", .5, .253, "lean_hist", .275
for n in ("v_old", "v_new"): O.PLACE[n], O.HIND[n], O.SAYS[n] = "id", .5, .233
for n in ("t_old", "t_new"): O.PLACE[n], O.HIND[n], O.SAYS[n] = "id", .5, .278
for n in ("fd_old", "fd_new", "desk", "desk_new", "desk_nosess", "desk_c"): O.PLACE[n], O.HIND[n] = "us", .5
O.PLACE |= dict(dayh="us", bills="cr"); O.HIND |= dict(dayh=.6, bills=1.)


def panel(x2=False, low=0):
    R = O.panel(x2); m = 2 if x2 else 1; t = f"_{low}{m}"; C = pd.read_parquet(PF / "data/coin.parquet"); I = pd.read_parquet(PF / "data/idx.parquet"); U = pd.read_parquet(PF / "data/us.parquet"); s = lambda x: cal(x.dropna().index, x.dropna()); u = O.fx().pct_change(); o = {}
    f, l, g, h, n = (s(C[k + t]) for k in ("flow_old", "lean_old", "flow_gap", "lean_gap", "net")); o["f_old"], o["l_old"], o["f_gap"], o["l_gap"] = f, l, g, h; d = (n - .56 * g - .44 * h).dropna(); o["f_net"], o["l_net"] = g + d.reindex(g.index).fillna(0), h + d.reindex(h.index).fillna(0)
    if not x2 and not low: c = csv(R23 / "review_costs_crypto/returns_flow_and_lean_one_account_rebuilt.csv"); d = (c - .56 * g - .44 * h).dropna(); o["f_chain"], o["l_chain"] = g + d.reindex(g.index).fillna(0), h + d.reindex(h.index).fillna(0)
    for k, a in dict(v_old="vote_old1", v_new="vote_new1", t_old="three_old", t_new="three_new").items(): q = s(I[f"{a}_{m}"]); o[k] = (1 + q) * (1 + u.reindex(q.index).fillna(0)) - 1
    for k in ("fd_old", "fd_new", "desk", "desk_new", "desk_nosess"): o[k] = s(U[f"{k}_{m}"])
    D = pd.DataFrame(o); return R.reindex(R.index.union(D.index)).join(D)


def margin(w, m, small=.5, moc=False, p=""):
    q = pd.read_parquet(PF / "data/us_use.parquet"); d = next(k for k in w.index if k.startswith(("desk", "fd_", "fresh"))); e = "engA_x" if "engA_x" in w else "engineA"
    return w.get(e, 0) / m["us"] * .9 + w[d] / m["us"] * (small * q[p + "lots"] + .3 * q[p + "hedge"] + .5 * (q[p + "report"] + q[p + "session"] + (q[p + "bought"] if moc else 0)))


def add_day(R, menu, acc, x2=False, small=.5, moc=False, file=None, qm=.3, wd=None):
    """day half on spare margin; each year's cut uses that January's weights"""
    cap, fc, fu = ACC[acc]; p = R23 / "review_nq_shares/data" / (file or ("day_mine_x2.csv" if x2 else "day_mine.csv")); d = csv(p); d = d.reindex(pd.date_range(d.index[0], END)).fillna(0); k = pd.Series(1., d.index)
    for y in range(2020, 2027): w, m = O.weights(R if wd is None else wd, max(y, 2022), menu, cap, fc, fu); r = ((1 - margin(w, m, small, moc, "fd_" if any(n.startswith("fd_") for n in menu) else "")) / qm).clip(0, 1); r = r.reindex(pd.date_range(r.index[0], END)).ffill().reindex(d.index).fillna(1.); k[k.index.year == y] = r[k.index.year == y]
    Z = R.copy(); Z["dayh"] = (d * k).reindex(Z.index); wk = k["2022":][k["2022":].index.dayofweek < 5]; return Z, (round(100 * float((wk < .999).mean()), 1), round(float(wk.mean()), 2))


BASEW = O.weights
def wts(menu, day, keep):
    """the round 22 reviewer's weights, plus the day half (all of the US money, no money of its own) and the bills"""
    def f(R, year, menu_, cap, fc, fu, corr=.35, days=364):
        w, m = BASEW(R, year, menu, cap, fc, fu, corr, days)
        if day: w["dayh"] = day * m["us"]
        if keep < 1: w["bills"] = (1 - keep) * m["cr"]
        return w, m
    return f


def chain(R, menu, acc, day=0., keep=1., **k):
    Z = R.copy(); Z["bills"] = BILL.reindex(Z.index, method="ffill"); O.weights = wts(menu, day, keep)
    try: return O.chain(Z, menu, *ACC[acc], **k)
    finally: O.weights = BASEW


def plan(R, menu, day=False, bill=.036):
    T = O.plan(R, menu)
    if day:
        r = R["dayh"].loc[:END].dropna(); n = len(r) / 365; five = r.rolling(5).sum(); mu = min(r.mean(), r["2022":].mean()) * 365; vol = r["2022":].rolling(5).sum().std() * 73 ** .5; se = five.std() * 73 ** .5 / n ** .5; a, b = mu * n / (n + 2) * .6, r.mean() * 365 - 1.75 * se; T.loc["dayh"] = dict(years=n, mean=mu, vol=vol, a=a, b=b, plan=min(a, b))
    T.loc["bills"] = dict(years=99., mean=bill, vol=0., a=bill, b=bill, plan=bill); return T


def forward(R, w, m, T, fu, fc=1., keep=1., read="added", edge="plan", crash=.1, joint=.5, fail=.015, L=42, N=8000, seed=1, twin=.8, across=.3, loss=1., contagion=0., usjoint=0., colour=False, cap_loss=True, days=1095):
    """Three-year paths by blocks of 42 days at the same dates for every book (coin books from July 2024 on, always together). read 'fixed': .27 / .253 a dollar, added up (round 22). 'added', 'net': 10 October 2025 prices on the
    live positions of a random day of 2024-26, books added up or netted; at most what stands on the exchanges is lost, all of it when the loss comes within 3% of the positions. contagion: one-day fall of IDX and US on a coin crash. usjoint: the day half is stopped (earns 0) for 42 days after it."""
    rng = np.random.default_rng(seed); X = R.loc["2016-01-01":END]; n = len(X); b = list(w.index); pl = np.array([O.PLACE[k] for k in b]); first = X.index.get_loc(pd.Timestamp("2024-07-01")); k = -(-days // L); c = pl == "cr"
    A = X.reindex(columns=b).copy()
    if "bills" in b: A["bills"] = 0.
    A = A - np.where(c, A.iloc[first:].mean(), A.mean()); V = A.to_numpy(np.float32).copy()
    for q in range(len(b)):
        hole = ~np.isfinite(V[:, q])
        if not c[q] and hole.any(): V[hole, q] = rng.choice(V[~hole, q], hole.sum())
    st = rng.integers(0, n, (N, k)); sc = np.where(st >= first, st, rng.integers(first, n, (N, k))); step = np.arange(L); ix = ((st[:, :, None] + step) % n).reshape(N, -1)[:, :days]; ic = (first + (sc[:, :, None] - first + step) % (n - first)).reshape(N, -1)[:, :days]
    hit = rng.random((N, days)) < crash / 365; j0 = X.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit)):
        if rng.random() < joint: z = min(L, days - d, 42); ix[a, d:d + z] = j0 + np.arange(z)
    t = T.loc[b]; p = t["plan"].to_numpy(float); c0 = np.where(c, 0., CASH); c0[[q for q, x in enumerate(b) if x == "dayh"]] = 0.; keepers = np.array([x == "bills" for x in b])
    mu = p if edge == "plan" else np.where((p > c0) & ~keepers, c0 + (p - c0) / 2, p); C = np.where(pl[:, None] == pl, twin, across); np.fill_diagonal(C, 1.); mean = mu + (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * (t.vol / np.sqrt(t.years + 2)).to_numpy(float)
    nh = int(hit.sum()); H = np.zeros((N, days), np.float32)
    if read == "fixed": H[hit] = min(keep, loss * sum(w[q] * O.LOSS[q] for q in b if q in O.LOSS) / m["cr"])
    else: i = np.random.default_rng(seed + 77).integers(0, len(SH["net"]), nh); z = loss * SH[read][i] * fc; up = .03 * SH["gross"][i] * fc; H[hit] = np.where(z > keep - up, keep, z) if cap_loss else np.minimum(z, 1.)
    pots = {}
    for q in ("cr", "id", "us"):
        o = np.nonzero(pl == q)[0]; u = w.to_numpy(float)[o] / m[q]; r = (V[:, o] @ u.astype(np.float32))[ic if q == "cr" else ix] + ((mean[:, o] @ u) / 365)[:, None].astype(np.float32) - ((fu - 1) * FIN / 365 if q == "us" else 0.)
        pots[q] = np.maximum(np.where(hit, -H, r) if q == "cr" else r - contagion * hit, -1.)
    gone = rng.random((N, 2)) < 1 - (1 - fail) ** 3; when = np.where(gone, rng.integers(0, days, (N, 2)), days + 9); W = np.empty((N, days), np.float32); val = np.ones(N)
    for y in range(days // 365):
        s = slice(365 * y, 365 * y + 365); tot = np.full((N, 365), 1 - m.sum())
        for q, r in pots.items():
            e = m[q] * np.cumprod(1 + r[:, s], 1)
            if q == "cr":
                for z in (0, 1): e = np.where((when[:, z] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= when[:, z][:, None]), e * (1 - keep / 2), e)
            tot = tot + e
        W[:, s] = val[:, None] * tot; val = W[:, s.stop - 1].astype(float)
    dd = 100 * (1 - W / np.maximum(np.maximum.accumulate(W, 1), 1)).max(1); g = 100 * (np.maximum(val, 1e-9) ** (365 / days) - 1); at = lambda h: (lambda z: z[:, 1:] / z[:, :-1] - 1)(np.column_stack([np.ones(N), W[:, h - 1::h]])); mo = at(30); q = lambda v, a: float(np.percentile(v, a))
    o = dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), fall=q(dd, 50), bad=q(dd, 95), half=100 * float((dd >= 50).mean()), down=100 * float((val < 1).mean()), wm=q(100 * mo.min(1), 50), wmbad=q(100 * mo.min(1), 5), hit=100 * m["cr"] * float(H[hit].mean()))
    if colour:
        for a, z in (("day", at(1)), ("week", at(7)), ("month", mo)): be = runs(z <= 0); o |= {"g_" + a: 100 * float((z > 0).mean()), "run_" + a: q(be, 50), "runbad_" + a: q(be, 95)}
    return o


def paths(R, menu, acc, T, day=0., keep=1., seeds=range(1, 6), N=5000, **k):
    cap, fc, fu = ACC[acc]; w, m = wts(menu, day, keep)(R, 2027, menu, cap, fc, fu); return pd.DataFrame([forward(R, w, m, T, fu, fc, keep, seed=s, N=N, **k) for s in seeds])


def one(P): g = P.mean(); return f"{g.yr:.1f} / {g.bad:.0f} / {g.half:.2f}"
def same_fall(P, B): z = ((P.yr - 4) / P.bad - (B.yr - 4) / B.bad) * B.bad; return f"{z.mean():+.1f} ({z.min():+.1f} to {z.max():+.1f})"
