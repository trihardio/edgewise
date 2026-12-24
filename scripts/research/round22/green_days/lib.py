"""Books, money limits, January weights, the chain of years, and the count of green days."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize, nnls
H = Path(__file__).resolve().parent; END = pd.Timestamp("2026-12-20"); CASH = .04; BILL = CASH / 365
T = pd.read_csv(H / "data/books.csv", index_col=0); PL = T.place; R1, R2 = (pd.read_parquet(H / f"data/R{c}.parquet").astype(float) for c in (1, 2))
# peak gross per unit of the crypto books, from round 19 and 20 (mix.S and mix21.NEW21)
G = dict(flow2=1.5, flow1=1, listing2=2, listing1=.5, unlock=2, rotcore=1, bounce=1, mlbook=1, picker=1, venue=2, cascade=1, volopt=1.5, lean=1, teamexit=1, kick=1, upgrade=2, prize=2, crashnet=1, asone=1, miner=1, drain=1, etf=1, wcoin=1,
         btc4=1, shared=1.3, calmbull=1, flowv=1.5, leanv=1, leanokx=1, reopen=2, six=1)
BIG = {"twpub", "twmain", "twtpex", "grain", "farm", "phys"}                      # orders too big for a $50,000 account
BAD = {"insider", "mlbook", "lockup"}                                             # review of round 19: no edge at real costs; kept in the "all books" pool only
CARRY = {"carry", "carry3"}
SOLD = {"volopt", "asone", "calmnot"}                                              # sell options or short the VIX: they buy green days with rare big losses, ruled out for this lab
LADDER = {"crashnet", "cascade"}                                                  # buy more as a coin falls further: ruled out with doubling down
HEDGED = {"carry", "carry3", "fasth", "flow1", "flow2", "flowv", "shared", "picker", "lean", "leanv", "leanokx", "six", "miner", "teamexit", "kick", "paper", "unlock", "listing1", "listing2", "upgrade", "prize", "venue", "reopen"}   # long against short by rule
fl = pd.read_parquet(H.parents[1] / "round21/review_portfolio/Rc.parquet", columns=["flowlist"]).flowlist   # December of the Flow Book from the sister simulator, so that its loss is not hidden
tb = pd.read_parquet(H.parents[1] / "round20/carry/data/tbill.parquet").tbill / 36500; tb.index = pd.DatetimeIndex(tb.index).tz_localize(None).normalize().as_unit("ns"); tb = tb[~tb.index.duplicated()].reindex(R1.index).ffill().fillna(0)
assert 0 <= tb.max() * 365 < .06                                                 # the file is in percent a year
for R in (R1, R2):
    k = R.index > R.flowv.last_valid_index(); R.loc[k, "flowv"] = fl.reindex(R.index)[k]
    for n in ("carry", "carry3"): R[n] = R[n] - tb                               # their idle money earned Treasury bills: a green day for nothing. Taken off on all their money, which is too much rather than too little
TOP = {"kick": .10}                                                              # borrow limits: about $5,000 of a $50,000 account can be used (its review)


def money(names, gross):
    """Dollars of real money one unit of a book ties up. gross: crypto positions allowed per dollar of exchange money, or (gross, leverage in the US account)."""
    g, u = gross if isinstance(gross, tuple) else (gross, 1.); return pd.Series({n: (1 / u if PL[n] == "us" else 1.) if PL[n] != "cr" or n in CARRY else G[n] / g for n in names})


def cov(h, k=.3):
    """5-day covariance a year, correlations halved towards zero by 30%, no book calmer than 3% a year: gaps hide in quiet books."""
    x = h.rolling(5, min_periods=5).sum() if h.notna().all().all() else h.apply(lambda s: s.dropna().rolling(5).sum()); C = x.cov(min_periods=200) * 73; v = C.to_numpy().copy(); s = np.sqrt(np.diag(v)); c = np.nan_to_num(v / np.outer(s, s)); c = (1 - k) * c + k * np.eye(len(s))
    e, V = np.linalg.eigh(c); c = (V * np.maximum(e, .02)) @ V.T; s = np.maximum(s, .03); return c * np.outer(s, s)


def menu(R, y, pool, top=12, same=.7, minyears=1., score="sr", place_max=None):
    """Books to hold in year y, from earlier days only: at least a year old, beat cash at 2x costs, best first, a same bet only once."""
    h = R.loc[:f"{y-1}-12-31", pool]; n = h.notna().sum() / 365; h = h.loc[:, n >= minyears - .01]; n = n[h.columns]
    ex = h.mean() * 365 - np.where(PL[h.columns] == "cr", 0, CASH); vol = h.rolling(5).sum().std() * 73 ** .5; sr = ex / vol.clip(lower=.03) * n / (n + 2)
    wk = h.resample("W").sum(min_count=1); C = wk.corr(min_periods=26); out = []
    for b in sr[sr > 0].sort_values(ascending=False).index:
        if all(not C.loc[b, a] > same for a in out) and (place_max is None or sum(PL[a] == PL[b] for a in out) < place_max): out.append(b)
        if len(out) == top: break
    return out, ex[out], sr[out]


def weights(R, y, ns, ex, how="sharpe", gross=2., cap=None, book=.35, vol=None, k0=.5, tilt=1., shrink=.3):
    """Units per dollar of the account. how: sharpe | erc | minvar | equal | green | growth. Then scaled up to the money, or to `vol`."""
    cap = cap or dict(cr=.5, id=.4, us=.5); h = R.loc[:f"{y-1}-12-31", ns]; C = cov(h, shrink); c = money(ns, gross).to_numpy(); s = np.sqrt(np.diag(C)); n = len(ns); yr = (h.notna().sum() / 365).to_numpy()
    sr = ex.to_numpy() / s; sr = (sr * yr + k0 * 2) / (yr + 2)                                          # shrink every Sharpe towards k0 with the weight of two years
    mu = sr * s; pl = PL[ns].to_numpy()
    cons = [dict(type="ineq", fun=lambda w: 1 - c @ w, jac=lambda w: -c)] + [dict(type="ineq", fun=lambda w, o=(pl == p) * c, m=m: m - o @ w, jac=lambda w, o=(pl == p) * c: -o) for p, m in cap.items() if (pl == p).any()]
    lim = np.minimum(book / c, [TOP.get(n, 9.) for n in ns]); b = [(0, l) for l in lim]; w0 = .5 / c / n * np.minimum(1, 1)
    if how == "growth": f = lambda w: -(mu @ w) + .5 * w @ C @ w; g = lambda w: -mu + C @ w; cons = cons + ([dict(type="ineq", fun=lambda w: vol ** 2 - w @ C @ w, jac=lambda w: -2 * C @ w)] if vol else []); w = minimize(f, w0, jac=g, bounds=b, constraints=cons, method="SLSQP", options=dict(maxiter=300)).x
    else:
        if how == "sharpe": L = np.linalg.cholesky(C); d = nnls(L.T, np.linalg.solve(L, mu))[0]
        elif how == "minvar": L = np.linalg.cholesky(C); d = nnls(L.T, np.linalg.solve(L, np.full(n, s.mean() ** 2)))[0]
        elif how == "equal": d = 1 / s
        elif how == "money": d = 1 / c                                                                  # the same dollars in every book
        elif how == "half": d = 1 / c / s ** .5                                                         # between equal dollars and equal risk
        elif how == "erc": bud = np.where([b in HEDGED for b in ns], tilt, 1.); bud = bud / bud.sum(); z = minimize(lambda q: .5 * np.exp(q) @ C @ np.exp(q) - bud @ q, np.log(1 / s / n ** .5), jac=lambda q: np.exp(q) * (C @ np.exp(q)) - bud, method="L-BFGS-B").x; d = np.exp(z)
        elif how == "green":
            x = h.dropna(); x = h.fillna(0) if len(x) < 300 else x; X = [x.to_numpy() / 1., x.rolling(7).sum().iloc[6:].to_numpy(), x.rolling(30).sum().iloc[29:].to_numpy()]; L = np.linalg.cholesky(C); d0 = nnls(L.T, np.linalg.solve(L, mu))[0] + .02 / s
            sc = [.3 * (.1 / 365 ** .5), .3 * .1 * (7 / 365) ** .5, .3 * .1 * (30 / 365) ** .5]
            def f(q):
                w = np.exp(q); v = np.sqrt(w @ C @ w); u = w * .1 / v; t = 0; gr = np.zeros(n)
                for A, a in zip(X, sc): th = np.tanh(A @ u / a); t += th.mean(); gr += A.T @ (1 - th ** 2) / a / len(A)
                dw = .1 / v * (gr - (gr @ w) / v ** 2 * (C @ w)); return -t, -dw * w
            d = np.exp(minimize(f, np.log(d0), jac=True, method="L-BFGS-B", options=dict(maxiter=200)).x)
        w = d / d.sum()                                                                                 # then as much money as the limits allow, keeping the mix; money over a cap goes to the others
        for _ in range(60):
            w = w / (c @ w); w = np.minimum(w, lim)
            for p, m in cap.items():
                q = c[pl == p] @ w[pl == p]
                if q > m: w[pl == p] *= m / q
            if c @ w > .999: break
        w = w / max(1, c @ w)
        if vol: w = w * min(1, vol / np.sqrt(w @ C @ w))
    w = pd.Series(np.maximum(w, 0), ns); w[w * c < .004] = 0; return w[w > 0]


def chain(R, W, gross=2., move=(.001, .005, .001), t0=None, t1=END):
    """W: {year: units}. Books are kept at their units inside a place; money moves between places each January at a cost. Idle money earns nothing."""
    out, tot, prev = [], 1., None
    for y, w in W.items():
        a, b = pd.Timestamp(f"{y}-01-01"), min(pd.Timestamp(f"{y}-12-31"), t1); X = np.array(R.loc[a:b, w.index].fillna(0)); c = money(w.index, gross).to_numpy(); pl = PL[w.index].to_numpy(); m = np.array([c[pl == p] @ w.to_numpy()[pl == p] for p in ("cr", "id", "us")])
        us = pl == "us"; X[:, us] -= .055 / 365 * max(0, 1 - m[2] / max(w.to_numpy()[us].sum(), 1e-9))      # 5.5% a year on money borrowed in the US account
        E = np.column_stack([m[i] * np.cumprod(1 + np.maximum(X[:, pl == p] @ w.to_numpy()[pl == p] / m[i], -1)) if m[i] > 0 else np.zeros(len(X)) for i, p in enumerate(("cr", "id", "us"))]); t = E.sum(1) + 1 - m.sum()
        if prev is not None: t = t * (1 - np.abs(m - prev) @ move)
        out.append(pd.Series(tot * t, R.loc[a:b].index)); tot = out[-1].iloc[-1]; prev = E[-1] / t[-1]
    x = pd.concat(out); return (x / x.shift(1).fillna(1.) - 1)


def runs(neg): z = np.asarray(neg, bool); c = np.maximum.accumulate(np.where(~z, np.arange(1, len(z) + 1), 0)); return int((np.arange(1, len(z) + 1) - c).max())


def green(x, full=False):
    """Shares of green days (all, weekdays, weekend), weeks and months; days that beat Treasury bills; worst day, week, month, fall; longest red runs."""
    x = x[:"2026-11-30"]; e = (1 + x).cumprod(); d = 100 * (1 - (e / np.maximum(e.cummax(), 1))); w = (1 + x).resample("W").prod() - 1; m = (1 + x).resample("ME").prod() - 1; k = x.index.day_of_week < 5; a = x[k]; under = (d > 1e-9)
    o = dict(yr=100 * (e.iloc[-1] ** (365 / len(x)) - 1), sr=x.mean() / x.std() * 365 ** .5, vol=100 * x.std() * 365 ** .5, dd=d.max(), day=100 * (x > 0).mean(), wkday=100 * (a > 0).mean(), wkend=100 * (x[~k] > 0).mean(), bills=100 * (x > BILL).mean(), week=100 * (w > 0).mean(), month=100 * (m > 0).mean(),
             wd=100 * x.min(), ww=100 * w.min(), wm=100 * m.min(), rd=runs(x < 0), rw=runs(w < 0), rm=runs(m < 0), under=runs(under))
    if full: y = (1 + x).groupby(x.index.year).prod() - 1; o["years"] = " ".join(f"{100*v:+.0f}" for v in y); b = x.index.year != y.idxmax(); o["exbest"] = 100 * ((1 + x[b]).prod() ** (365 / b.sum()) - 1)
    return o


def quiet(R, y, pool, floor):
    """Books that moved less than `floor` a year (5-day swings) before year y: they tie up money and add little return."""
    h = R.loc[:f"{y-1}-12-31", pool]; return [n for n in pool if h[n].notna().sum() >= 364 and h[n].dropna().rolling(5).sum().std() * 73 ** .5 < floor]


def go(pool, how="sharpe", gross=2., cap=None, book=.35, vol=None, top=12, place_max=None, years=range(2022, 2027), same=.7, score=R2, k0=.5, R=R2, floor=0., tilt=1., shrink=.3):
    W = {}
    for y in years: ns, ex, _ = menu(score, y, [n for n in pool if n not in quiet(score, y, pool, floor)] if floor else pool, top, same, place_max=place_max); W[y] = weights(score, y, ns, ex, how, gross, cap, book, vol, k0, tilt, shrink)
    return chain(R, W, gross), W


REAL = [n for n in R2.columns if n not in BIG | BAD | SOLD | LADDER]; ALL = list(R2.columns)
if __name__ == "__main__":                                                       # self-check: no future, limits kept
    rng = np.random.default_rng(0)
    for how in ("sharpe", "erc", "minvar", "equal", "green", "growth"):
        x, W = go(REAL, how); Z = R2.copy(); Z.loc["2025":] = rng.normal(0, .03, Z.loc["2025":].shape); V = go(REAL, how, score=Z)[1]
        assert all(np.allclose(W[y], V[y]) for y in (2022, 2023, 2024, 2025)), how
        for y, w in W.items(): c = money(w.index, 2.); assert (c * w).sum() <= 1.002 and all((c * w)[PL[w.index] == p].sum() <= m + .002 for p, m in dict(cr=.5, id=.4, us=.5).items()), (how, y)
        g = green(x); print(how, {k: round(float(v), 1) for k, v in g.items()}); print("   2026:", W[2026].round(2).to_dict())
    assert runs([1, 1, 0, 1, 1, 1]) == 3 and runs([0, 0]) == 0 and runs([1]) == 1
