"""Holdable menus, account weights (equal risk, crypto place levered), rolling chain, bootstrap."""
from lib import *
STAND = {"flow1": "flow2", "listing1": "listing2"}                     # old version is dropped once the new one has a year of data
CAP = CAP_ = dict(cr=.5, id=.4, us=.4)
FULL = ["flow2", "listing2", "bounce", "venue", "picker", "rotcore", "volopt", "leaders", "nrank", "state", "idxevent", "engineA", "cef"]
CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]
HOT = ["flow2", "listing2", "leaders", "nthree", "pyramid", "engineA"]
HOT8 = HOT + ["picker", "rotcore"]
ACC = dict(steady=(CORE, 1., dict(cr=.35, id=.35, us=.35)), aggressive=(CORE, 2., CAP_), moonshot=(HOT, 2.5, CAP_))


def weights(R, year, menu, f=1., how="E", cap=CAP):
    """Units per dollar of the whole account, and the money in each place. Uses data before 1 January of `year` only."""
    h = R.loc[:f"{year-1}-12-31"]; live = lambda n: h[n].notna().sum() >= 364
    ns = [n for n in menu if live(n)] + [o for o, n in STAND.items() if n in menu and not live(n)]
    w = pd.Series(erc(cov(h[ns])) if how == "E" else 1 / len(ns), ns); w = w / w.sum(); pl = PL[ns]
    for _ in range(50):
        m = w.groupby(pl).sum(); over = [p for p in m.index if m[p] > cap[p] + 1e-9]
        if not over: break
        for p in over: w[pl == p] *= cap[p] / m[p]
        fr = [p for p in m.index if w[pl == p].sum() < cap[p] - 1e-9]; q = pl.isin(fr); w[q] *= 1 + (1 - w.sum()) / w[q].sum()
    m = w.groupby(pl).sum().reindex(["cr", "id", "us"]).fillna(0); w[pl == "cr"] *= f
    return w, m


def pots(R, w, m):
    X = R[w.index].fillna(0).to_numpy(); return np.column_stack([X @ (w * (PL[w.index] == p)).to_numpy() / m[p] if m[p] > 0 else np.zeros(len(X)) for p in m.index])


def chain2(R, menu, f=1., how="E", years=range(2022, 2027), vt=None, end=END, cap=CAP):
    out, prev, tot, W = [], None, 1., {}
    for y in years:
        w, m = weights(R, y, menu, f, how, cap); W[y] = w; a, b = f"{y}-01-01", min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(end)); P = pots(R, w, m); ix = R.index
        P = pd.DataFrame(P, ix)
        if vt:
            q = P[:a].iloc[:-1].tail(365).std(); s = (q / P.rolling(60).std().shift(1)).clip(.5, vt)[a:b].fillna(1.); s[1] = s[1].clip(upper=1.); z = s.copy(); c = np.ones(3)
            for i in range(len(s)): v = s.to_numpy()[i]; c = np.where(abs(v / c - 1) > .15, v, c); z.iloc[i] = c
            P = P[a:b] * z
        E = np.cumprod(1 + P[a:b].to_numpy(), axis=0) * m.to_numpy(); t = E.sum(1) + 1 - m.sum()          # places at their cap leave the rest in cash
        if prev is not None: t = t * (1 - (abs(m.to_numpy() - prev) * [.001, .005, .001]).sum())
        out.append(pd.Series(tot * t, P[a:b].index)); tot = out[-1].iloc[-1]; prev = E[-1] / E[-1].sum()
    x = pd.concat(out); return x.pct_change().fillna(x.iloc[0] - 1), W


def plan(R, half=False):
    """Yearly arithmetic mean to plan with, per sleeve."""
    r = R[:END]; T = r.notna().sum() / 365; mu = np.minimum(r.mean(), r["2022":].mean()) * 365; c = pd.Series({n: cash_usd(n) for n in R}); k = T / (T + 2) * HS[R.columns]
    e = c + (mu - c) * k; e = e.where(mu > c, mu); return c.where(e > c, e) + (e - c).clip(lower=0) * .5 if half else e


NP, ND, BL = 4000, 1095, 21; rng = np.random.default_rng(19); NW = len(pd.date_range("2022-01-01", END))
_new = rng.random((NP, ND)) < 1 / BL; _new[:, 0] = True; _st = rng.integers(0, NW, (NP, ND)); _pos = np.maximum.accumulate(np.where(_new, np.arange(ND), 0), axis=1)
DR = ((np.take_along_axis(_st, _pos, 1) + np.arange(ND) - _pos) % NW).astype(np.int16)
FAIL = np.where(rng.random((NP, 2)) < 1 - (1 - .015) ** 3, rng.integers(0, ND, (NP, 2)), ND + 1)        # day each of two exchanges fails, if it does; it takes half of the crypto place


def boot(R, w, m, case="plan", fail=True):
    r = R["2022":END].fillna(0)[list(w.index)]
    if case != "tested": r = r - r.mean() + plan(R, case == "half")[w.index] / 365
    P = pots(r, w, m); P[1.5 * P < -.85] = -1.; L = np.log1p(np.maximum(P, -.999999)).astype(np.float32); eq = np.ones(NP); path = np.empty((NP, ND), np.float32)
    for y in range(3):
        s = slice(y * 365, (y + 1) * 365); E = np.zeros((NP, 365))
        for j in range(3):
            e = np.exp(np.cumsum(L[DR[:, s], j], axis=1)) * m.iloc[j]
            if j == 0 and fail:
                for k in (0, 1): e = e - e * np.where(np.arange(s.start, s.stop)[None, :] >= np.where(FAIL[:, k] // 365 == y, FAIL[:, k], ND + 1)[:, None], .5, 0)
            E += e
        path[:, s] = eq[:, None] * E; eq = path[:, s.stop - 1].astype(float)
    pk = np.maximum(np.maximum.accumulate(path, axis=1), 1); dd = 1 - (path / pk).min(1); mo = path[:, 29::30]; mr = mo[:, 1:] / mo[:, :-1] - 1
    g = 100 * (eq ** (1 / 3) - 1); q = lambda v, *p: [round(float(z), 1) for z in np.percentile(v, p)]
    return dict(yr=q(g, 5, 50, 95), dd=q(100 * dd, 50, 95), worst_month=q(100 * mr.min(1), 50, 5), half_peak=round(100 * (dd >= .5).mean(), 1), half_start=round(100 * (path.min(1) <= .5).mean(), 1), lose3y=round(100 * (eq < 1).mean(), 1))


def summ(x):
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1; y = (1 + x).groupby(x.index.year).prod() - 1; b = y.idxmax(); k = x.index.year != b
    return dict(**{a: round(v, 2 if a == "sr" else 1) for a, v in stat(x).items()}, wm=round(100 * m.min(), 1), exbest=round(100 * ((1 + x[k]).prod() ** (365 / k.sum()) - 1), 1), years=" ".join(f"{100*v:+.0f}" for v in y))


def gross(w, m):
    c = w[PL[w.index] == "cr"]; return float((c * K[c.index]).sum() / m["cr"])
