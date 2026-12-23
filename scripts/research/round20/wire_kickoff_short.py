"""Wiring of the kick-off short from the reviewer's own code (review_wildcard/fan_book.py): the yearly model and choice, and the test fixture.
usage (through heavy.py): wire_kickoff_short.py config | fixture
writes config/round20/kickoff_short.json, tests/fixtures/round20/kickoff_short.npz
2027 = the same procedure on data to 21 December 2026: ridge on every match before it, then the 4 of 24 settings with the best past Sharpe."""
import glob
import json
import os
import sys
from pathlib import Path

ME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ME + '/review_wildcard')
import fan_book as F
import fan_ev as V
import numpy as np
import pandas as pd

ROOT = os.path.abspath(ME + '/../../..')
END = '2026-12-21'
FROM, TO = pd.Timestamp('2026-04-05'), pd.Timestamp('2026-04-19 12:00')
sec = lambda t: int(pd.Timestamp(t).timestamp())
E, X = F.load()
P = F.ridge(E, X)


def model(y):
    """The ridge of F.ridge for one year, as numbers that can be kept: forecast = (x - mean) / sd @ b + a."""
    tr = (E.h + pd.Timedelta('24h') < pd.Timestamp(f'{y}-01-01')).values
    m, s = X[tr].mean(0), X[tr].std(0) + 1e-12
    A, out = (X - m) / s, {'mean': m.tolist(), 'sd': s.tolist(), 'matches': int(tr.sum())}
    for h in (6, 24):
        t = E[f'y{h}'].clip(-.15, .20).values
        b = np.linalg.solve(A[tr].T @ A[tr] + 100 * np.eye(A.shape[1]), A[tr].T @ (t[tr] - t[tr].mean()))
        out[str(h)] = {'b': b.tolist(), 'a': float(t[tr].mean())}
        te = (E.ko.dt.year == y).values
        print(y, h, 'rows', te.sum(), 'largest gap to the reviewer', np.abs(A[te] @ b + t[tr].mean() - P[h][te]).max() if te.any() else None)
    return out


def picks(y):
    full = pd.date_range('2022-01-01', min(f'{y - 1}-12-31', END))
    gross = {h: F.fills(E, h)[0].fillna(0).values for h in (6, 24)}
    s = {st: F.sharpe(F.daily(E, F.weights(E, P, st), gross[st[0]], st[0]).reindex(full, fill_value=0)) for st in F.settings()}
    best = sorted(s, key=lambda st: -s[st])[:4]
    print(y, [(st, round(float(s[st]), 2)) for st in best])
    return [list(st) for st in best]


def memory(before):
    """The matches the two averages of recent falls can still reach: each token's last 12 and the last 60 of all."""
    e = E[E.ko < before]
    keep = e.index.isin(e.index[-60:]) | e.index.isin(e.groupby('s').tail(12).index)
    return [[r.s, sec(r.ko), round(float(r.y6), 10)] for r in e[keep].itertuples()]


def config():
    out = {'about': 'Kick-off short, round 20, from the reviewer\'s rebuild (review_wildcard/fan_book.py) by wire_kickoff_short.py. years: ridge model and the four '
                    'settings [hours held, margin over cost, size] of each year; 2027 on data to 21 December 2026. facts: order of the 15 facts. '
                    'memory: [token, kick-off, fall in 6 hours] of the last matches before the live record starts.',
           'facts': [f'kind {k}' for k in F.KINDS] + ['r24', 'r72', 'r72_up_ucl', 'log_v24_v30', 'log_v24', 'home', 'own12', 'all60'],
           'years': {str(y): {'picks': picks(y), **model(y)} for y in (2026, 2027)}, 'memory': memory(pd.Timestamp('2100-01-01'))}
    with open(ROOT + '/config/round20/kickoff_short.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))
    print('memory', len(out['memory']), pd.Timestamp(out['memory'][-1][1], unit='s'))


def fixture():
    """Two weeks of April 2026: the hours of all eleven tokens, the calendar rows, and what the reviewer did with each match."""
    out = {}
    hours = pd.date_range(FROM.floor('D') - pd.Timedelta('32D'), TO + pd.Timedelta('2D'), freq='h')
    for s in V.CLUBS + ['ALPINE', 'BTC']:
        d = V.bars(s).reindex(hours)[['o', 'h', 'l', 'c', 'q']]
        d['q'] = d.q.round(2)
        if s == 'BTC':
            d[['h', 'l', 'c', 'q']] = 0
        out[s] = np.round(d.values * 1e8)
        assert np.abs(out[s]).max() < 2**53
        out[s] = out[s].astype(np.int64)
    rows = []
    for s in V.CLUBS:
        for f in sorted(glob.glob(V.D + f'espn/{s}_*.tsv')):
            for ln in Path(f).read_text(encoding='utf-8').splitlines():
                p = ln.rstrip('\n').split('\t')
                if FROM - pd.Timedelta('20D') < pd.Timestamp(p[1].rstrip('Z')) < TO + pd.Timedelta('30D'):
                    rows.append([s, p[0], p[1], p[2], p[3], p[4], p[8]])
    f1 = [ln.split('\t')[:2] for ln in Path(V.D, 'f1/2026.tsv').read_text(encoding='utf-8').splitlines()]
    ok = F.allowed(E, F.TRUE)
    _, held, g = F.book(E, P, ok, (2024, 2025, 2026), start='2024-01-19')
    half = np.maximum(E.tick / E.o / 2, .0003)
    want = []
    for i in np.flatnonzero((E.ko >= FROM) & (E.ko < TO)):
        x = E.iloc[i]
        fill = [x.sell] + [x[f'buy{h}'] if x[f'buy{h}'] == x[f'buy{h}'] else x[f'wide{h}'] for h in (6, 24)]
        est = [x.o * (1 - half[i])] + [x.o * (1 - x[f'y{h}']) * (1 + half[i]) for h in (6, 24)]
        if fill[0] != fill[0]:
            fill = est
        elif fill[1] != fill[1] or fill[2] != fill[2]:        # one side has no print: the review estimates that holding time from the bars
            fill = [fill[0]] + [fill[j] if fill[j] == fill[j] else fill[0] * est[j] / est[0] for j in (1, 2)]
        want.append({'s': x.s, 'ko': sec(x.ko), 'kind': x.kind, 'ok': bool(ok[i]), 'p6': float(P[6][i]), 'p24': float(P[24][i]),
                     'w6': float(held[i, 0]), 'w24': float(held[i, 1]), 'g6': float(g[6][i]), 'g24': float(g[24][i]), 'fill': [float(v) for v in fill]})
    meta = {'first': sec(hours[0]), 'rows': rows, 'f1': f1, 'want': want, 'memory': memory(FROM)}
    np.savez_compressed(ROOT + '/tests/fixtures/round20/kickoff_short.npz', meta=json.dumps(meta), **out)
    print(len(want), 'matches', sum(w['w6'] + w['w24'] > 0 for w in want), 'traded', os.path.getsize(ROOT + '/tests/fixtures/round20/kickoff_short.npz') // 1000, 'KB')


if __name__ == '__main__':
    {'config': config, 'fixture': fixture}[sys.argv[1]]()
