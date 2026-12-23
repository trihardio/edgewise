"""Wiring of the two calendar fades (upgrade_fade, prize_fade) from the reviewer's own code: joined event lists, yearly picks, fixture.
usage (through heavy.py): wire_wildcard.py picks | check | fixture     writes config/round20/event_fades.json, tests/fixtures/round20/event_fades.npz
The review's roll() is run once more with 2027 added: the five settings with the best past Sharpe on data to 21 December 2026."""
import json
import os
import sys

ME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ME + '/review_wildcard')
import numpy as np
import pandas as pd

from fade import *
import prize_book as Z
from union import finish, lab_events

ROOT = os.path.abspath(ME + '/../../..')
RV = ME + '/review_wildcard/'
OUT = os.environ.get('WILD_OUT', RV + 'data/')


def upgrades():
    a = pd.read_parquet(RV + 'data/up_facts.parquet')[['sym', 'pv', 'h', 't', 'ven']]
    b = lab_events('data/up_all.parquet')[['sym', 'pv', 'h', 't', 'ven']]
    U = finish(pd.concat([a, b[~b.sym.isin(['BTCUSDT'])]]).sort_values('h', kind='stable'))
    return U[Z.dedupe(U, np.ones(len(U), bool))].reset_index(drop=True)


def prizes():
    a = pd.read_parquet(RV + 'data/prize_facts.parquet')[['sym', 'pv', 'h', 't', 'ven', 'kind']]
    b = lab_events('data/camp_ev.parquet')
    b['kind'] = b.w
    U = finish(pd.concat([a, b[['sym', 'pv', 'h', 't', 'ven', 'kind']]]).sort_values('h', kind='stable').drop_duplicates(['sym', 'h', 'kind']))
    for k in ('start', 'end', 'both'):
        U['k_' + k] = Z.dedupe(U, np.ones(len(U), bool) if k == 'both' else (U.kind == k).values)
    return U


def picks():
    out = {}
    for nm, U, st, w, y0 in (('upgrade', upgrades(), UP, up_w, 2022), ('prize', prizes(), Z.ST, Z.w_of, 2023)):
        U.to_parquet(OUT + f'wire_{nm}.parquet')
        R, _ = run(U, st, w)
        R.columns = pd.Index(list(R.columns), tupleize_cols=False)
        r, _ = roll(R, range(y0, 2027))
        print(nm, len(U), stats(r))
        old = pd.read_csv(RV + f'returns_{nm}_fade_corrected.csv', index_col=0).ret
        print('   largest gap to the review', float(np.abs(old.values - r.values).max()))
        out[nm] = {}
        for y in (2025, 2026, 2027):
            s = R[(R.index >= '2020-01-01') & (R.index < f'{y}-01-01')].apply(sharpe).sort_values(ascending=False)
            print('  ', y, [(k, round(v, 3)) for k, v in s.head(7).items()])
            out[nm][str(y)] = [list(k) for k in s.index[:5]]
        t = R.loc['2026', [tuple(x) for x in out[nm]['2027']]].mean(axis=1)
        print('   the 2027 picks in 2026', stats(t))
    json.dump(out, open(OUT + 'wire_picks.json', 'w'), indent=1)


def store():
    """Every notice of the lab's downloads in the shape event_notices keeps, read once at its release."""
    sys.path.insert(0, ROOT + '/src')
    from lemma.forwardtest import event_notices as en
    D, S = ME + '/wildcard/data/', {'names': {'binance': sorted(BN), 'gone': [], 'bybit': sorted(BY)}, 'notices': {}}
    for c in en.CATALOGS:
        for ln in open(D + f'notice/{c}.tsv', encoding='utf-8'):
            p = ln.rstrip('\n').split('\t')
            f = D + f'notice/body/{p[2]}.txt'
            t = open(f, encoding='utf-8').read() if os.path.exists(f) else None
            S['notices'].setdefault(p[2], dict(key=p[2], ven='binance', src=c, rel=int(p[1]) / 1000, versions=[dict(seen=int(p[1]) / 1000, title=p[3], text=t, start=0, end=0)]))
    for k in en.KINDS:
        for ln in open(D + f'bybit/{k}.tsv', encoding='utf-8'):
            p = ln.rstrip('\n').split('\t')
            key = p[7].rstrip('/').rsplit('/', 1)[-1]
            f = D + f'bybit/up/{key}.txt'
            t = open(f, encoding='utf-8').read() if k == 'maintenance_updates' and os.path.exists(f) else None
            S['notices'].setdefault(key, dict(key=key, ven='bybit', src=k, rel=int(p[1]) / 1000, url=p[7], about=p[4] + ' ' + p[6],
                                              versions=[dict(seen=int(p[1]) / 1000, title=p[5], text=t, start=int(p[2] or 0) / 1000, end=int(p[3] or 0) / 1000)]))
    return en, S


def live_events(what):
    """The events the live reader would have had, with the review's facts and its 48 hour rule in one pass."""
    en, S = store()
    e = pd.DataFrame(en.events(S, what))
    f = [en.find(c, S['names']) for c in e.coin]
    e = e[[x is not None for x in f]].copy()
    e['pv'], e['sym'] = zip(*[x for x in f if x])
    h0 = int(px.IX[0].timestamp() // 3600)
    e['h'], e['t'] = e.hour - h0, pd.to_datetime(e.t, unit='s')
    e = e[(e.h >= 400) & (e.h < px.NH - 1)]
    ok = [(o := px.perp(s, v)) is not None and np.isfinite(o[0][[h, h - 72]]).all() for s, v, h in zip(e.sym, e.pv, e.h)]
    return e[ok].reset_index(drop=True)


def near(A, B, k=0):
    B = {s: g.h.values for s, g in B.groupby('sym')}
    return np.array([s in B and (np.abs(B[s] - h) <= k).any() for s, h in zip(A.sym, A.h)])


def check():
    en, S = store()
    e = pd.DataFrame(en.events(S, 'upgrade'))
    old = pd.read_parquet(RV + 'data/up_ev.parquet')
    old = old[(old.lead >= old.ven.map(dict(binance=2, bybit=1))) & (old.lead <= 45 * 24) & ~old.coin.isin(['BTC', 'ETH', 'USDT', 'USDC', 'BUSD'])]
    a = {(c, int(t.timestamp())) for c, t in zip(old.coin, old.t)}
    b = {(c, int(t)) for c, t in zip(e.coin[e.by == 'review'], e.t[e.by == 'review'])}
    print('upgrades, reviewer parser: his', len(a), 'mine', len(b), 'same', len(a & b), sorted(a - b)[:6], sorted(b - a)[:6])
    p = pd.DataFrame(en.events(S, 'prize'))
    q = Z.events()
    q = q[~q.coin.isin(['BTC', 'ETH', 'BNB', 'USDC'])]
    a = {(c, k, int(t.timestamp())) for c, k, t in zip(q.coin, q.kind, q.t)}
    b = {(c, k, int(t)) for c, k, t, w in zip(p.coin, p.kind, p.t, p.by) if w == 'review'}
    print('prizes, reviewer parser: his', len(a), 'mine', len(b), 'same', len(a & b), sorted(a - b)[:6], sorted(b - a)[:6])
    for what, file, y0, sts, w, joined in (('upgrade', 'up_all', 2022, UP, up_w, upgrades()), ('prize', 'camp_ev', 2023, Z.ST, Z.w_of, prizes())):
        L, E = lab_events(f'data/{file}.parquet'), live_events(what)
        l = E[E.by == 'lab']
        if what == 'prize':
            for k in ('start', 'end'):
                x = L[L.w == k]
                print('  lab', k, len(x), 'same hour', near(x, l[l.kind == k]).sum(), 'within 24 h', near(x, l[l.kind == k], 24).sum())
        else:
            m = near(L, l)
            print('  lab', len(L), 'same hour', m.sum(), L[~m][['c', 'd', 'ven', 'title']].head(8).to_string())
        U = finish(E.sort_values('h', kind='stable'))
        if what == 'upgrade':
            U = U[Z.dedupe(U, np.ones(len(U), bool))].reset_index(drop=True)
        else:
            U = U.drop_duplicates(['sym', 'h', 'kind']).reset_index(drop=True)
            for k in ('start', 'end', 'both'):
                U['k_' + k] = Z.dedupe(U, np.ones(len(U), bool) if k == 'both' else (U.kind == k).values)
        print(what, 'as the live reader has them', len(U), 'the review', len(joined), 'same hour', near(U, joined).sum(), near(joined, U).sum())
        U.to_parquet(OUT + f'live_{what}.parquet')
        R, _ = run(U, sts, w)
        R.columns = pd.Index(list(R.columns), tupleize_cols=False)
        print('   rolling, own choice each January', stats(roll(R, range(y0, 2027))[0]))
        P = json.load(open(OUT + 'wire_picks.json'))[what]
        for y in ('2026', '2027'):
            print('   the picks of', y, 'in 2026', stats(R.loc['2026', [tuple(x) for x in P[y]]].mean(axis=1)))
        s = R[R.index >= '2020-01-01'].apply(sharpe).sort_values(ascending=False)
        print('   2027 choice on this list', list(s.index[:6]))


def fixture(first='2026-10-05', days='21'):
    """Three weeks of real notices, bars and funding, and what the reviewer's engine makes of them with the picks of both years."""
    en, S = store()
    from lemma.forwardtest import upgrade_fade as uf
    h0 = int(px.IX[0].timestamp() // 3600)
    a = int((pd.Timestamp(first) - px.IX[0]) / pd.Timedelta('1h'))
    b, end = a + int(days) * 24, a + int(days) * 24 + 169
    P, want, coins, keys = json.load(open(OUT + 'wire_picks.json')), {}, {('BTCUSDT', 'binance'), ('ETHUSDT', 'binance')}, set()
    for what, sts_w in (('upgrade', up_w), ('prize', Z.w_of)):
        E = live_events(what)
        E = E[(E.h >= a) & (E.h < b)]
        keys |= set(E.key)
        U = finish(E.sort_values('h', kind='stable'))
        coins |= set(zip(E.sym, E.pv))
        if what == 'upgrade':
            U = U[Z.dedupe(U, np.ones(len(U), bool))].reset_index(drop=True)
        else:
            U = U.drop_duplicates(['sym', 'h', 'kind']).reset_index(drop=True)
            for k in ('start', 'end', 'both'):
                U['k_' + k] = Z.dedupe(U, np.ones(len(U), bool) if k == 'both' else (U.kind == k).values)
        for y in ('2026', '2027'):
            sts = [tuple(x) for x in P[what][y]]
            _, tr = run(U, sts, sts_w)
            want[f'{what}|{y}'] = {json.dumps(list(s)): [[U.sym[i], int(U.h[i]) + h0, float(w), float(v)] for i, w, v in tr[s]] for s in sts}
        print(what, len(E), 'events', len(U), 'kept', {k: sum(map(len, v.values())) for k, v in want.items()}, 'bybit', (U.pv == 'bybit').sum())
    k = C_coins()
    day = np.arange((a - 24) // 24, end // 24 + 1)
    dv = {s: np.nan_to_num(px.perp(s)[2]) for s in k}
    for d in day:
        med = {s: np.median(q[(d - 14) * 24:d * 24].reshape(14, 24).sum(1)) for s, q in dv.items()}
        coins |= {(s, 'binance') for s in sorted(med, key=lambda s: -med[s])[:16]}
    coins = sorted(coins)
    lo = a - 337
    arr = {n: np.stack([px.perp(s, v)[i][lo:end].astype(np.float32) for s, v in coins], 1) for i, n in enumerate(('open', 'fund', 'qv'))}
    avg = np.cumsum(px.average())[lo - 73:end]
    first_bar = [int(np.flatnonzero(np.isfinite(px.perp(s, v)[0]))[0]) + h0 for s, v in coins]
    meta = dict(lo=lo + h0, a=a + h0, b=b + h0, coins=coins, first=first_bar, want=want, notices={k: S['notices'][k] for k in sorted(keys)}, names=S['names'])
    arr['qv'] = np.round(arr['qv'] / 1e3).astype(np.float32)          # thousands of dollars are enough to choose by
    out = ROOT + '/tests/fixtures/round20/event_fades.npz'
    np.savez_compressed(out, meta=json.dumps(meta, ensure_ascii=False), avg=avg, **arr)
    print('fixture', len(coins), 'coins', len(keys), 'notices', os.path.getsize(out) // 1024, 'KB')
    # the average coin and the coin's facts from the live functions, fed with the same bars
    for h in (a + 5, a + 200):
        def hours(ven, s, f, n):
            o, _, q = px.perp(s, ven)
            i = range(max(f - h0, 0), min(f - h0 + n, h + 1))
            return {j + h0: (float(o[j]), float(np.nan_to_num(q[j]))) for j in i if np.isfinite(o[j])}
        uf.hours, uf.fb.coins, uf.binance_budget.bulk = hours, C_coins2, lambda: __import__('contextlib').nullcontext()
        c = np.cumsum(px.average())
        print('average coin, live function against the review', uf.average_coin(h + h0), c[h - 1] - c[h - 73])


def C_coins():
    k = px.C[(px.C.exchange == 'binance') & (px.C.cls != 'stable')].symbol
    return k[~k.str.contains('^(?:BTC|ETH|USDC|BUSD|PAXG|XAU|XAG|BTCDOM|DEFI|FDUSD|TUSD)')].tolist()


def C_coins2():
    k = px.C[(px.C.exchange == 'binance') & (px.C.cls != 'stable')].symbol
    return [s for s in k if np.isfinite(px.perp(s)[0][-2000:]).any()]


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
