"""Review rebuild, claim 1, step 3: yearly ridge, 24 settings, yearly choice of 4, fills from prints where they exist. Own code, written before opening fan6.py.
usage: fan_book.py            (needs data/fan_E.parquet, data/fan_T.parquet)"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SINCE = dict(PSG='2024-01-19', CITY='2024-01-19', ACM='2024-02-22', ASR='2024-04-10', ATM='2024-04-10', JUV='2024-04-10', SANTOS='2024-10-28', ALPINE='2024-01-19')
# every token that could be borrowed at the time, whatever its status today (Binance notices)
TRUE = {**SINCE, 'SANTOS': '2022-09-17', 'LAZIO': '2022-10-08', 'PORTO': '2022-10-08', 'BAR': '2024-01-20'}
UNTIL = dict(LAZIO='2026-10-01', PORTO='2026-12-13', BAR='2026-04-16')
CAP = dict(PSG=5000, CITY=5000, JUV=5000, ACM=5000, ATM=1000, ASR=1000, SANTOS=2000, ALPINE=4000, BAR=1000, LAZIO=2000, PORTO=2000)  # BAR/LAZIO/PORTO: my guess, no longer listed
PERP = dict(SANTOS='2024-10-28', ASR='2025-05-06', ALPINE='2025-05-06')
KINDS = 'uclgr uclko europa big cup league f1'.split()
FEE, BORROW = 0.001, 0.0035
MARG = (-.002, 0, .003, .006, .01, .02)


def load():
    E = pd.read_parquet(os.path.join(HERE, 'data/fan_E.parquet')).sort_values('ko').reset_index(drop=True)
    T = pd.read_parquet(os.path.join(HERE, 'data/fan_T.parquet'))
    E['ko'], T['ko'] = E.ko.astype('datetime64[s]'), T.ko.astype('datetime64[s]')
    E = E.merge(T, on=['s', 'ko'], how='left')
    E['y6'], E['y24'] = -E.f6, -E.f24
    # recent falls, only of matches that ended (6 h window closed) at least 6 h before
    end = (E.h + pd.Timedelta('12h')).values
    E['own'], E['all60'] = 0.0, 0.0
    for i in range(len(E)):
        past = np.flatnonzero(end[:i] <= E.h.values[i])
        own = past[E.s.values[past] == E.s.values[i]][-12:]
        E.loc[i, 'own'] = E.y6.values[own].mean() if len(own) else 0
        E.loc[i, 'all60'] = E.y6.values[past[-60:]].mean() if len(past) else 0
    X = np.column_stack([(E.kind == k).values for k in KINDS] + [E.r24, E.r72, E.r72.clip(lower=0) * E.kind.str.startswith('ucl'), np.log(E.v24.clip(lower=1) / E.v30.clip(lower=1)),
                                                                np.log(E.v24.clip(lower=1)), E.home, E.own, E.all60]).astype(float)
    return E, X


def ridge(E, X, pen=100, clip=(-.15, .20), only=None):
    P = {h: np.full(len(E), np.nan) for h in (6, 24)}
    for y in range(2022, 2027):
        cut = pd.Timestamp(f'{y}-01-01')
        tr = (E.h + pd.Timedelta('24h') < cut).values
        te = (E.ko.dt.year == y).values
        if only is not None:
            tr &= only
        m, s = X[tr].mean(0), X[tr].std(0) + 1e-12
        A = (X - m) / s
        for h in (6, 24):
            t = E[f'y{h}'].clip(*clip).values
            b = np.linalg.solve(A[tr].T @ A[tr] + pen * np.eye(A.shape[1]), A[tr].T @ (t[tr] - t[tr].mean()))
            P[h][te] = A[te] @ b + t[tr].mean()
    return P


def cost(E, h):
    """what the book thinks a round trip costs, from the tick seen before the match"""
    half = np.maximum(E.tick / E.o / 2, .0003)
    return 2 * (half + FEE) + BORROW * h / 24


def fills(E, h, slip=0.0, feex=1.0):
    """short return per unit sold. Prints where they exist, else hour opens less a half spread a side"""
    half = np.maximum(E.tick / E.o / 2, .0003)
    est = 1 - (1 + (-E[f'y{h}'])) * (1 + half) / (1 - half)
    b = E[f'buy{h}'].fillna(E[f'wide{h}'])
    real = 1 - b / E.sell
    g = real.where(E.sell.notna() & b.notna(), est)
    return g - 2 * FEE * feex - BORROW * feex * h / 24 - slip, real.notna()


def settings():
    return [(h, m, z) for h in (6, 24) for m in MARG for z in ('eq', 'edge')]


def weights(E, P, st):
    h, m, z = st
    edge = P[h] - cost(E, h).values
    w = np.where(edge > m, .25 if z == 'eq' else np.clip(.25 * edge / .02, .075, .5), 0.0)
    w = np.nan_to_num(w)
    # first come, first served inside a UTC day
    room, day, lim = 0, None, 1.0 if h == 6 else .5
    for i in np.flatnonzero(w):
        d = E.ko.values[i].astype('datetime64[D]')
        if d != day:
            day, room = d, lim
        w[i] = min(w[i], room)
        room -= w[i]
    return w


def allowed(E, uni):
    s = E.s.map(uni)
    u = E.s.map(UNTIL).fillna('2099')
    return (s.notna() & (E.ko >= pd.to_datetime(s.fillna('2099-01-01'))) & (E.ko < pd.to_datetime(u.replace('2099', '2099-01-01')))).values


def daily(E, w, g, h):
    d = (E.h + pd.Timedelta(hours=h)).dt.normalize()
    return pd.Series(w * g, index=d).groupby(level=0).sum()


def sharpe(r):
    return r.mean() / r.std() * 365**.5 if len(r) and r.std() > 0 else -9


def stats(r):
    eq = (1 + r).cumprod()
    yrs = len(r) / 365.25
    return dict(cagr=round((eq.iloc[-1]**(1 / yrs) - 1) * 100, 1), sharpe=round(sharpe(r), 2), dd=round((1 - eq / eq.cummax()).max() * 100, 1),
                years={int(y): round(((1 + x).prod() - 1) * 100, 1) for y, x in r.groupby(r.index.year)})


def book(E, P, ok, years, past_ok=None, npick=4, slip=0.0, feex=1.0, cash=None, start=None, shuffle=None):
    """past_ok: matches used to judge settings before each January (default: every club, as the coin set did not matter for a paper record)"""
    S, W, G = settings(), {}, {}
    for st in S:
        W[st] = weights(E, P, st)
    gross = {h: fills(E, h, slip, feex)[0].fillna(0).values for h in (6, 24)}
    days = pd.date_range(start or f'{years[0]}-01-01', '2026-12-21')
    past = {}
    for st in S:
        w = W[st] if past_ok is None else np.where(past_ok, W[st], 0)
        past[st] = daily(E, w, gross[st[0]], st[0])
    held = np.zeros((len(E), 2))
    for y in years:
        full = pd.date_range('2022-01-01', f'{y - 1}-12-31')
        rank = sorted(S, key=lambda st: -sharpe(past[st].reindex(full, fill_value=0)))
        for st in rank[:npick]:
            # the day limit applies to what can be traded, so weights are recut on the allowed matches
            Q = {st[0]: np.where(ok, P[st[0]], np.nan)}
            w = weights(E, Q, st)
            held[:, 0 if st[0] == 6 else 1] += np.where(E.ko.dt.year == y, w, 0) / npick
    if cash:
        eq, rec = cash, []
        order = np.argsort(E.ko.values)
        for i in order:
            if held[i].sum() == 0:
                continue
            want = held[i] * eq
            s = E.s.values[i]
            cap = .02 * E.v24.values[i]
            if not (s in PERP and E.ko.values[i] >= np.datetime64(PERP[s])):
                cap = min(cap, CAP[s] * E.o.values[i])
            k = min(1, cap / want.sum())
            held[i] *= k
            eq += (want * k * [gross[6][i], gross[24][i]]).sum()   # shortcut: books the profit at entry order, trades overlap by hours only
    r = daily(E, held[:, 0], gross[6], 6).add(daily(E, held[:, 1], gross[24], 24), fill_value=0).reindex(days, fill_value=0)
    return r, held, gross


if __name__ == '__main__':
    E, X = load()
    P = ridge(E, X)
    E['p6'], E['p24'] = P[6], P[24]
    for h in (6, 24):
        k = E[f'p{h}'].notna()
        print(h, 'rank corr of forecast and fall by year', {y: round(E[k & (E.ko.dt.year == y)][[f'p{h}', f'y{h}']].corr('spearman').iloc[0, 1], 2) for y in range(2022, 2027)})
    lab, true = allowed(E, SINCE), allowed(E, TRUE)
    Y = (2024, 2025, 2026)
    for nm, ok, y, kw in [('lab universe, no cap', lab, Y, {}), ('lab universe, $5,000', lab, Y, dict(cash=5000)), ('$25,000', lab, Y, dict(cash=25000)), ('$100,000', lab, Y, dict(cash=1e5)),
                          ('+1% slip', lab, Y, dict(slip=.01)), ('2x fee and borrow', lab, Y, dict(feex=2)), ('all 24 held', lab, Y, dict(npick=24)),
                          ('TRUE universe, no cap', true, Y, {}), ('TRUE universe, no cap from 2023', true, (2023, 2024, 2025, 2026), {}), ('TRUE universe, $5,000', true, Y, dict(cash=5000))]:
        r, held, g = book(E, P, ok, y, start='2024-01-19' if y == Y else None, **kw)
        t = held.sum(1) > 0
        n = (held * np.c_[g[6], g[24]]).sum(1)[t] / held.sum(1)[t]
        print(nm, stats(r), 'trades', t.sum(), 'days', E.ko[t].dt.date.nunique(), 'avg', round(n.mean() * 100, 2), 'win', round((n > 0).mean() * 100))
        if nm == 'TRUE universe, no cap from 2023':
            z = E[t & E.sell.isna().values][['s', 'ko']]
            z.to_csv(os.path.join(HERE, 'data/fan_need.csv'), index=False)
            print('  no prints yet for', len(z), z.s.value_counts().to_dict())
