"""Sleeve table, dollar returns, money limits, weight rules, account simulator. See FREEZE.md."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize
H = Path(__file__).resolve().parent; R19 = H.parent; R18 = R19.parent / "round18/portfolio/cache"
END = "2026-11-30"; CASH_US, CASH_IDR = .04, .057
V = "review_"
# file, place, money per unit (IDX, US), peak gross per unit (crypto), hindsight factor, yearly return at 2x cost (reviewer), extra yearly drag not in the series
S = dict(
    flow2=(V+"flowbook/rebuilt_flow_grid10.csv", "cr", 1.5, .75, 27.9, 0),
    flow1=("R18:flow", "cr", 1.0, .75, None, 0),
    listing2=(V+"shorts/returns_listing_short_review.csv", "cr", 2.0, .6, 25.0, 0),
    listing1=("R18:listing", "cr", .5, .6, None, 0),
    unlock=(V+"shorts/returns_unlock_short_review.csv", "cr", 2.0, .4, 7.1, 0),
    rotcore=(V+"trend/returns_rotation_plus_core_rebuilt.csv", "cr", 1.0, .4, 58.0, 0),
    bounce=(V+"rescue_crypto/returns_failed_bounce_corrected.csv", "cr", 1.0, .4, 11.5, 0),
    mlbook=(V+"ml_crypto/corrected_ml_book_choice_from_all_models.csv", "cr", 1.0, .8, 0.0, 0),
    picker=(V+"ml_crypto/rebuilt_picker_chooser_with_december.csv", "cr", 1.0, .4, 21.5, 0),
    venue=(V+"events/returns_venue_fade_corrected.csv", "cr", 2.0, .6, 6.8, 0),
    cascade=(V+"events/returns_cascade_rebuilt.csv", "cr", 1.0, .5, 11.0, 0),
    volopt=(V+"options/returns_vol_regime_corrected.csv", "cr", 1.5, .6, 9.6, 0),
    leaders=(V+"idx52w/returns_rebuilt_single_rule.csv", "id", 1, .6, 25.0, 0),
    pyramid=(V+"idx52w/returns_rebuilt_five_pyramid.csv", "id", 1, .5, 25.6, 0),
    state=(V+"rescue_stocks/returns_trend_splice.csv", "id", 1, .65, 14.5, 0),
    rescue=(V+"rescue_stocks/returns_rescue_splice.csv", "id", 1, .5, 16.4, 0),
    nrank=(V+"ml_idx/returns_rebuilt_neural_rank_book.csv", "id", 1, .65, 19.7, 0),
    nthree=(V+"ml_idx/returns_rebuilt_neural_three.csv", "id", 1, .5, 30.0, 0),
    idxevent=("events/returns_idx_event_book.csv", "id", 1, .4, 12.0, 0),
    v10=("R18:v10", "id", 1, .5, None, 0), altv4=("R18:altv4", "id", 1, .5, None, 0),
    engineA=(V+"us_leverage/data/A_like_for_like.csv", "us", 1, .6, 20.6, 0),
    cef=(V+"wildcard/returns_discount_snapback_corrected.csv", "us", 1, .65, 15.7, .043),   # 3 points dead funds + 1.3 dividend tax
    lockup=("us_factory/returns_lockup_fade.csv", "us", 1, .3, 10.6, 0),
    insider=(V+"us_factory/returns_insider_scorecard_corrected.csv", "us", 1, .3, -9.6, 0),
    macro=(V+"macro/returns_macro_mix_vol10_review.csv", "us", .3, .5, 6.0, 0),
    tcarry=(V+"macro/returns_trend_carry_vol10_review.csv", "us", .3, .5, 8.0, 0))
N = list(S); PL = pd.Series({n: S[n][1] for n in N}); K = pd.Series({n: float(S[n][2]) for n in N}); HS = pd.Series({n: S[n][3] for n in N})
CASH = pd.Series({n: 0. if PL[n] == "cr" or n in ("macro", "tcarry", "lockup") else (CASH_US if PL[n] == "us" else None) for n in N}, dtype=float)
GMAX = 3.0


def fx():
    d = pd.read_csv(H / "data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]); p = d.pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE")
    p.index = pd.to_datetime(p.index); x = (p.USD / p.IDR); return x.reindex(pd.date_range(x.index[0], "2026-12-22")).ffill()      # dollars per rupiah


def load(cost=1):
    """Calendar-day dollar returns, NaN before a sleeve starts. cost=2 takes a flat daily charge that matches the reviewer's 2x-cost yearly return."""
    f = fx().pct_change().fillna(0); o = {}
    for n in N:
        p = S[n][0]
        if p.startswith("R18:"): d = pd.read_parquet(R18 / f"{p[4:]}.parquet"); s = d["ret2" if cost == 2 else "ret"]
        else: d = pd.read_csv(R19 / p); s = pd.Series(d.ret.to_numpy(float), pd.to_datetime(d.iloc[:, 0], utc=True))
        s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize().as_unit("ns"); s = s.groupby(level=0).apply(lambda x: (1 + x).prod() - 1)
        ix = pd.date_range(s.index[0], s.index[-1]); s = s.reindex(ix).fillna(0.); drag = S[n][5]
        if cost == 2 and not p.startswith("R18:"): g = np.log1p(s).sum() / len(s) * 365; drag += max(0, g - np.log1p(S[n][4] / 100))
        s = s - drag / 365
        if PL[n] == "id": s = (1 + s) * (1 + f.reindex(ix).fillna(0)) - 1
        o[n] = s
    return pd.DataFrame(o).sort_index()


def cash_usd(n): return CASH[n] if np.isfinite(CASH[n]) else CASH_IDR - .044        # rupiah cash less the rupiah's yearly fall, 2021-26


def stat(x):
    x = np.asarray(x, float); e = np.concatenate([[1.], np.cumprod(1 + x)]); y = len(x) / 365
    return dict(yr=100 * (e[-1] ** (1 / y) - 1), vol=100 * x.std() * 365 ** .5, sr=x.mean() / x.std() * 365 ** .5, dd=100 * (1 - e / np.maximum.accumulate(e)).max())


def cov(X, shrink=.3):
    """Yearly covariance from 5-day sums, because the three markets close at different hours."""
    Y = X.rolling(5).sum(); s = X.std() * 365 ** .5; s = np.maximum(s, 1e-4); C = Y.corr(min_periods=200).fillna(0).to_numpy() * (1 - shrink)
    np.fill_diagonal(C, 1.); return C * np.outer(s, s)


def limits(names):
    """A w <= b rows: IDX money, crypto money, all money."""
    idx = np.array([1. if PL[n] == "id" else 0 for n in names]); cr = np.array([K[n] / GMAX if PL[n] == "cr" else 0 for n in names]); us = np.array([K[n] if PL[n] == "us" else 0 for n in names])
    return np.array([idx, cr, idx + cr + us]), np.array([.5, .5, 1.])


def fit(w, names, L):
    A, b = limits(names); w = w / w.sum() * L
    for _ in range(200):                                            # shrink the places that break a limit, give the units back to the others
        for r in (0, 1):
            u = A[r] @ w
            if u > b[r]: w = np.where(A[r] > 0, w * b[r] / u, w)
        u = A[2] @ w
        if u > 1: w = w / u
        g = L / w.sum(); x = w * g
        if g < 1.0001 or (A @ x > b + 1e-9).any(): break
        w = x
    return w


def rule_M(mu, C, names, L, cap=.25):
    A, b = limits(names); n = len(names); f = lambda w: -(mu @ w - w @ C @ w); j = lambda w: -(mu - 2 * C @ w)
    c = [{"type": "ineq", "fun": lambda w: b - A @ w, "jac": lambda w: -A}, {"type": "ineq", "fun": lambda w: L - w.sum(), "jac": lambda w: -np.ones(n)}]
    r = minimize(f, np.full(n, .2 / n), jac=j, bounds=[(0, cap * L)] * n, constraints=c, method="SLSQP", options=dict(maxiter=500, ftol=1e-10)); assert r.success, r.message
    return np.where(r.x < .01, 0, r.x)


def erc(C):
    s = np.sqrt(np.diag(C)); R = C / np.outer(s, s); R = R * .5; np.fill_diagonal(R, 1.); x = np.ones(len(R))
    for _ in range(300): x = np.sqrt(x / (R @ x).clip(1e-9)); x /= x.sum()
    return x / s


def shrunk(X):
    T = X.notna().sum() / 365; c = np.array([cash_usd(n) for n in X]); m = X.mean() * 365; return (c + (m - c) * T / (T + 2)).to_numpy()


def january(R, year, rule, L, menu=N, lookback=None):
    h = R.loc[:f"{year-1}-12-31", menu]; ok = [n for n in menu if h[n].notna().sum() >= 364]; h = h[ok]
    mu, C = shrunk(h), cov(h)
    w = rule_M(mu, C, ok, L) if rule == "M" else fit(erc(C) if rule == "E" else np.ones(len(ok)), ok, L)
    return pd.Series(w, ok).reindex(menu).fillna(0)


def money(w):
    """Share of the account in each place. Spare money is split in proportion."""
    A, _ = limits(list(w.index)); us = A[2] - A[0] - A[1]; m = pd.Series([A[1] @ w, A[0] @ w, us @ w], ["cr", "id", "us"]); return m / m.sum()


def run_year(R, w, vt=None, cap=None):
    """One calendar year, three separate pots, each with fixed weights on its own money. Returns pot values by day, start total = 1."""
    m = money(w); E = {}
    for p in ("cr", "id", "us"):
        if m[p] < 1e-9: E[p] = np.zeros(len(R)); continue
        x = R[w.index].fillna(0).to_numpy() @ (w * (PL[w.index] == p)).to_numpy() / m[p]
        if vt is not None: x = x * vt[p]
        E[p] = m[p] * np.cumprod(1 + np.maximum(x, -1))
    return pd.DataFrame(E, R.index), m


def overlay(R, w, d0, d1):
    """Volatility target per pot: January's own trailing-year volatility of the new weights over the last 60 days."""
    out = {}
    for p, top in (("cr", 1.5), ("id", 1.), ("us", 1.5)):
        x = R[w.index].fillna(0) @ (w * (PL[w.index] == p)); q = x[:d0].iloc[:-1].tail(365).std(); s = (q / x.rolling(60).std().shift(1)).clip(.5, top)[d0:d1].fillna(1).to_numpy()
        z = np.empty(len(s)); c = 1.
        for i, v in enumerate(s): c = v if abs(v / c - 1) > .15 else c; z[i] = c
        out[p] = z
    return out


def chain(R, W, vt=False, end=END):
    """W: {year: weights}. Daily account returns, with the yearly transfer cost."""
    e, tot, prev, T = [], 1., None, 0.
    for y, w in W.items():
        d = R.loc[f"{y}-01-01":min(f"{y}-12-31", end)]; E, m = run_year(d, w, overlay(R, w, d.index[0], d.index[-1]) if vt else None)
        c = 0 if prev is None else sum(abs(m[p] - prev[p]) * (.005 if p == "id" else .001) for p in m.index)
        s = E.sum(axis=1); e.append(tot * (1 - c) * s); tot = e[-1].iloc[-1]; prev = E.iloc[-1] / s.iloc[-1]
    x = pd.concat(e); return x.pct_change().fillna(x.iloc[0] - 1)
