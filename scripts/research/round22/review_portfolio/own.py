"""Reviewer's own code for the round 22 accounts: panel from the source files, weights, yearly chain, colours, plan, forward paths. Imports nothing from the lab."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; R19, R20, R21, R22 = (RS / f"round{k}" for k in (19, 20, 21, 22)); END = pd.Timestamp("2026-11-30"); CASH, FIN = .04, .055
SIX = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_d"]
PLACE = dict(flowc="cr", flow1="cr", lean_two="cr", lean_hist="cr", vote_new1="id", three_new="id", engineA="us", fresh_d="us", fast_d="us", plain_d="us", engineA_paid="us")
ACC = dict(steady=(dict(cr=.35, id=.35, us=.4), 1., 1.), aggressive=(dict(cr=.5, id=.4, us=.4), 2., 1.), moonshot=(dict(cr=.5, id=.4, us=.4), 2.25, 1.25))
GROSS = dict(flowc=1.5, lean_two=.9); LOSS = dict(flowc=.27, lean_two=.253); STAND = dict(flowc="flow1", lean_two="lean_hist"); FEE = dict(cr=.001, id=.005, us=.001)
HIND = dict(flowc=.75, lean_two=.5, vote_new1=.5, three_new=.5, engineA=.6, fresh_d=.5); SAYS = dict(lean_two=.275, vote_new1=.233, three_new=.278)


def cal(idx, val):
    s = pd.Series(np.asarray(val, float), pd.DatetimeIndex(pd.to_datetime(pd.Series(np.asarray(idx).astype(str)), utc=True, format="mixed")).tz_localize(None).normalize()).dropna()
    s = (1 + s).groupby(level=0).prod() - 1; return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)


def csv(p): d = pd.read_csv(p); return cal(d.iloc[:, 0], d.iloc[:, 1])


def fx():
    d = pd.read_csv(R19 / "portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]); p = d.pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); p.index = pd.to_datetime(p.index)
    x = p["USD"] / p["IDR"]; return x.reindex(pd.date_range(x.index[0], "2026-12-23")).ffill()


def drag(s, yr): return s - max(0., np.log1p(s[:END]).mean() * 365 - np.log1p(yr / 100)) / 365          # a flat daily charge that lands on the reviewer's return at double costs


def panel(x2=False):
    """Dollar returns by calendar day, from the reviewers' files. Flow Book with the list is round 21's corrected series; r1.py rebuilds it."""
    z = "_x2" if x2 else ""; o = {}; D = R22 / "portfolio/data"
    o["flowc"] = pd.read_parquet(R21 / "review_portfolio/Rc.parquet", columns=["flowc"]).flowc.dropna(); f = pd.read_parquet(RS / "round18/portfolio/cache/flow.parquet")[["ret"]].reset_index(); o["flow1"] = cal(f.iloc[:, 0], f.iloc[:, 1])
    a = pd.read_parquet(D / "pairs_lean.parquet"); o["lean_two"] = cal(a.index, a["lean_two" + z]); o["lean_hist"] = cal(a.index, a["lean_old" + z])
    b = pd.read_parquet(D / "pairs_idx.parquet"); u = fx().pct_change()
    for n in ("vote_new1", "three_new"): s = cal(b.index, b[n + z]); o[n] = (1 + s) * (1 + u.reindex(s.index).fillna(0)) - 1
    o["engineA"] = csv(R19 / "review_us_leverage/data/A_like_for_like.csv")
    for n, k in (("fresh_d", "fresh_hedged"), ("fast_d", "paper_hedged"), ("plain_d", "fresh")): o[n] = csv(R22 / f"review_us_dead/returns_filing_drift_{k}_dead_in.csv")
    if x2:                                                                       # no series at double costs: Flow Book (its own review 27.9 against 34.8% or so), Engine A, Filing Drift
        q = csv(R19 / "review_flowbook/rebuilt_flow_grid10.csv")[:END]; o["flowc"] = o["flowc"] - (np.log1p(q).mean() - np.log1p(.279) / 365)
        for n, v in (("engineA", 20.6), ("fresh_d", 19.7), ("fast_d", 13.9), ("plain_d", 24.2)): o[n] = drag(o[n], v)
    return pd.DataFrame(o).sort_index()


def balance(C):
    """equal risk by coordinate descent (another method than the lab's)"""
    n = len(C); w = 1 / np.sqrt(np.diag(C))
    for _ in range(500):
        for i in range(n): b = C[i] @ w - C[i, i] * w[i]; w[i] = (-b + np.sqrt(b * b + 4 * C[i, i] / n)) / (2 * C[i, i])
    return w / w.sum()


def weights(R, year, menu, cap, fc, fu, corr=.35, days=364):
    """units per dollar, money by place, from days before 1 January of `year`"""
    h = R[R.index < f"{year}-01-01"]; src = {n: c for n in menu for c in [next((c for c in (n, STAND.get(n)) if c in h and h[c].notna().sum() >= days), None)] if c}
    X = pd.DataFrame({n: h[c] for n, c in src.items()}); s = np.maximum(X.std() * 365 ** .5, .08).to_numpy(); K = X.rolling(5).sum().corr(min_periods=200).fillna(0).to_numpy() * corr; np.fill_diagonal(K, 1.)
    w = pd.Series(balance(K * np.outer(s, s)), X.columns); pl = w.index.map(PLACE)
    m = w.groupby(pl).sum(); share = w / m.reindex(pl).to_numpy(); full = pd.Series(False, m.index)                                       # caps: cut a place to its cap, spread the rest over the open places in proportion
    for _ in range(9):
        full |= m > pd.Series(cap).reindex(m.index) + 1e-12; free = m[~full]; fixed = pd.Series(cap).reindex(m.index)[full].sum()
        if free.empty: m = pd.Series(cap).reindex(m.index); break
        m = pd.concat([pd.Series(cap).reindex(m.index)[full], free * (1 - fixed) / free.sum()]).reindex(m.index)
        if not (m[~full] > pd.Series(cap).reindex(m.index)[~full] + 1e-12).any(): break
    m = m.reindex(["cr", "id", "us"]).fillna(0); w = share * m.reindex(pl).to_numpy(); return w * np.where(pl == "cr", fc, np.where(pl == "us", fu, 1.)), m


def chain(R, menu, cap, fc, fu, reset="D", years=range(2022, 2027), corr=.35, fin=FIN, usfee=.002, R_w=None, info=None):
    """The account day by day. reset D: books of one place held at fixed parts every day for free. M: books run on inside the month and every monthly reset is paid (crypto .15%, IDX .5%, US .2% of what is traded)."""
    total, prev, out = 1., None, []
    for y in years:
        w, m = weights(R if R_w is None else R_w, y, menu, cap, fc, fu, corr); r = R.loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), END), w.index].fillna(0.); eq = {}
        if info is not None: info[y] = (w, m)
        for p in m.index[m > 0]:
            b = [n for n in w.index if PLACE[n] == p]; u = w[b].to_numpy() / m[p]; X = r[b].to_numpy(); lev = (fu - 1) * fin / 365 if p == "us" else 0.
            if reset == "D": eq[p] = m[p] * np.cumprod(1 + np.maximum(X @ u - lev, -1.))
            else:
                pot, v, held, mon = m[p], [], None, r.index.month
                for k in np.unique(mon): Z = X[mon == k]; want = u * pot; pot -= 0 if held is None else np.abs(want - held).sum() * dict(cr=.0015, id=.005, us=usfee)[p]; g = np.cumprod(1 + Z, 0); q = pot + ((g - 1) * want).sum(1) - pot * lev * np.arange(1, len(Z) + 1); v.append(q); pot = max(q[-1], 0.); held = g[-1] * want
                eq[p] = np.concatenate(v)
        t = 1 - m.sum() + sum(eq.values())
        if prev is not None: t = t * (1 - sum(abs(m[p] - prev[p]) * FEE[p] for p in m.index))
        prev = {p: (eq[p][-1] / t[-1] if p in eq else 0.) for p in m.index}; out.append(pd.Series(total * t, r.index)); total = out[-1].iloc[-1]
    e = pd.concat(out); return e / e.shift(1).fillna(1.) - 1


def stats(r):
    e = np.concatenate([[1.], np.cumprod(1 + r.to_numpy())]); y = (1 + r).groupby(r.index.year).prod() - 1; m = (1 + r).resample("ME").prod() - 1; k = r.index.year != y.idxmax(); q = r[k]
    return dict(yr=round(100 * (e[-1] ** (365 / len(r)) - 1), 1), sr=round(r.mean() / r.std() * 365 ** .5, 2), dd=round(100 * (1 - e / np.maximum.accumulate(e)).max(), 1), wm=round(100 * m.min(), 1), exbest=round(100 * ((1 + q).prod() ** (365 / len(q)) - 1), 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def longest(b):
    c = m = 0
    for v in b: c = c + 1 if v else 0; m = max(m, c)
    return m


def green(r, skip=None):
    """share of green days, weeks (Monday to Sunday) and months, longest red runs; skip: leave out one calendar year"""
    o = {}
    for n, k in (("day", None), ("week", "W"), ("month", "ME")): z = r if k is None else (1 + r).resample(k).prod() - 1; z = z[z.index.year != skip]; o[n] = round(100 * float((z > 0).mean()), 1); o["run_" + n] = longest(z.to_numpy() <= 0)
    return o | dict(weekday=round(100 * float((r[r.index.dayofweek < 5] > 0).mean()), 1), weekend=round(100 * float((r[r.index.dayofweek > 4] > 0).mean()), 1), worst=round(100 * float(r.min()), 1), on=str(r.idxmin().date()))


def runs(red):
    ru = be = np.zeros(len(red), int)
    for i in range(red.shape[1]): ru = np.where(red[:, i], ru + 1, 0); be = np.maximum(be, ru)
    return be


def plan(R, menu, hind=HIND, says=SAYS, since="2022"):
    """The written rule: lowest of the mean cut for few years and hindsight, the mean less 1.75 standard errors, and the reviewer's number."""
    o = {}
    for n in menu:
        r = R[n].loc[:END].dropna(); T = len(r) / 365; five = r.rolling(5).sum(); m = r.mean() * 365; r5 = r[since:]; mu = min(m, r5.mean() * 365); vol = r5.rolling(5).sum().std() * 73 ** .5; se = five.std() * 73 ** .5 / T ** .5; c0 = 0. if PLACE[n] == "cr" else CASH
        a = c0 + (mu - c0) * T / (T + 2) * hind[n] if mu > c0 else mu; o[n] = dict(years=T, mean=mu, vol=vol, a=a, b=m - 1.75 * se, plan=min(a, m - 1.75 * se, says.get(n, 9.)))
    return pd.DataFrame(o).T


def forward(R, w, m, T, fu, edge="plan", crash=.1, joint=.5, fail=.015, L=42, N=8000, seed=1, twin=.8, across=.3, loss=1., contagion=0., colour=False):
    """3-year paths, my own way: whole blocks of 42 calendar days drawn from 2016 to Nov 2026 at the same dates for all books. Where a block lies before July 2024 (no Lean yet) both coin books take the days of another
    block from July 2024 on, always together (their mean is taken out over those days). Every path draws its own error in each book's mean. Crash: Poisson days, coins at the worst prices of 10 Oct 2025, `joint` of them start the stock books on 20 Feb 2020.
    contagion: extra one-day fall of the IDX and US money on a crash day. Two exchanges, each fails with `fail` a year and takes half of the coin money."""
    rng = np.random.default_rng(seed); X = R.loc["2016-01-01":END]; n = len(X); b = list(w.index); pl = np.array([PLACE[k] for k in b]); days = 1095; first = X.index.get_loc(pd.Timestamp("2024-07-01")); k = -(-days // L)
    A = X[b]; A = A - A.mean().where(pl != "cr", A.iloc[first:].mean()); V = np.array(A, np.float32); own = {q: V[np.isfinite(V[:, q]), q] for q in range(len(b))}
    for q in range(len(b)):                                                      # stock books: a hole is filled from the book's own days (only before a book existed)
        hole = ~np.isfinite(V[:, q])
        if pl[q] != "cr" and hole.any(): V[hole, q] = rng.choice(own[q], hole.sum())
    st = rng.integers(0, n, (N, k)); sc = np.where(st >= first, st, rng.integers(first, n, (N, k))); step = np.arange(L); ix = ((st[:, :, None] + step) % n).reshape(N, -1)[:, :days]; ic = (first + (sc[:, :, None] - first + step) % (n - first)).reshape(N, -1)[:, :days]
    hit = rng.random((N, days)) < crash / 365; j0 = X.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit)):
        if rng.random() < joint: z = min(41, days - d); ix[a, d:d + z] = j0 + np.arange(z)
    t = T.loc[b]; p = t["plan"].to_numpy(float); c0 = np.where(pl == "cr", 0., CASH); mu = p if edge == "plan" else np.where(p > c0, c0 + (p - c0) / 2, p) if edge == "half" else t["mean"].to_numpy(float)
    C = np.where(pl[:, None] == pl, twin, across); np.fill_diagonal(C, 1.); M = mu + (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * (t.vol / np.sqrt(t.years + 2)).to_numpy(float)
    deep = min(1., loss * sum(w[q] * LOSS[q] for q in b if q in LOSS) / m["cr"]); pots = {}
    for q in ("cr", "id", "us"):
        o = np.nonzero(pl == q)[0]; u = w.to_numpy()[o] / m[q]; r = (V[:, o] @ u.astype(np.float32))[ic if q == "cr" else ix] + ((M[:, o] @ u) / 365)[:, None].astype(np.float32) - ((fu - 1) * FIN / 365 if q == "us" else 0.)
        pots[q] = np.maximum(np.where(hit, -deep, r) if q == "cr" else r - contagion * hit, -1.)
    gone = rng.random((N, 2)) < 1 - (1 - fail) ** 3; when = np.where(gone, rng.integers(0, days, (N, 2)), days + 9); W = np.empty((N, days), np.float32); val = np.ones(N)
    for y in range(3):
        s = slice(365 * y, 365 * y + 365); tot = np.full((N, 365), 1 - m.sum())
        for q, r in pots.items():
            e = m[q] * np.cumprod(1 + r[:, s], 1)
            if q == "cr":
                for z in (0, 1): e = np.where((when[:, z] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= when[:, z][:, None]), e * .5, e)
            tot = tot + e
        W[:, s] = val[:, None] * tot; val = W[:, s.stop - 1].astype(float)
    fall = 100 * (1 - W / np.maximum(np.maximum.accumulate(W, 1), 1)).max(1); g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1); at = lambda h: (lambda z: z[:, 1:] / z[:, :-1] - 1)(np.column_stack([np.ones(N), W[:, h - 1::h]])); mo = at(30); q = lambda v, a: round(float(np.percentile(v, a)), 1)
    o = dict(yr=q(g, 50), lo=q(g, 5), hi=q(g, 95), fall=q(fall, 50), bad=q(fall, 95), half=round(100 * float((fall >= 50).mean()), 2), halfstart=round(100 * float((W.min(1) <= .5).mean()), 2), down=round(100 * float((val < 1).mean()), 1), wm=q(100 * mo.min(1), 50), wmbad=q(100 * mo.min(1), 5))
    if colour:
        for a, z in (("day", at(1)), ("week", at(7)), ("month", mo)): be = runs(z <= 0); o |= {"g_" + a: round(100 * float((z > 0).mean()), 1), "run_" + a: q(be, 50), "runbad_" + a: q(be, 95)}
        o |= dict(wd=q(100 * at(1).min(1), 50), wdbad=q(100 * at(1).min(1), 5))
    return o
