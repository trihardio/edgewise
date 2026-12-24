"""Independent rebuild of TruEV Early Bird, written from the lab's words before its code was opened.
Own Kalshi download (fetch.py) and own Yahoo hourly bars. Makes data/panel.parquet: one row a strike and hour."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
H = Path(__file__).resolve().parent; D = H / 'data'; HR = 3600; DAY = 86400


def yahoo(s):
    r = json.loads((D / f'{s}_yahoo.json').read_text())['chart']['result'][0]
    x = pd.Series(r['indicators']['quote'][0]['close'], index=np.array(r['timestamp'], dtype=np.int64)).dropna()
    x = x[(x.index % HR) == 0]                      # drops the live, unfinished bar
    return pd.Series(np.log(x.values), index=x.index.values + HR)     # known when the hour is OVER


def at(s, t): return s.values[np.searchsorted(s.index.values, t, side='right') - 1]


def f(x): return np.nan if x is None else float(x)


def load():
    ms = json.loads((D / 'markets.json').read_text(encoding='utf-8'))
    m = pd.DataFrame([dict(t=x['ticker'], e=x['event_ticker'], K=x.get('floor_strike'), typ=x.get('strike_type'), res=x.get('result'),
        val=x.get('expiration_value'), op=x['open_time'], cl=x['close_time'], st=x.get('settlement_ts'), status=x['status']) for x in ms])
    for c in ('op', 'cl', 'st'):
        z = pd.to_datetime(m[c], utc=True, format='ISO8601'); m[c] = (z - pd.Timestamp(0, tz='UTC')) / pd.Timedelta(seconds=1)
    m['d'] = pd.to_datetime(m.e.str.split('-').str[1], format='%y%b%d'); m['d0'] = (m.d - pd.Timestamp(0)) // pd.Timedelta(seconds=1)
    m['val'] = pd.to_numeric(m.val, errors='coerce')
    return m


def events(m):
    g = m[m.val.notna()].groupby('d0')
    e = pd.DataFrame(dict(val=g.val.first(), nval=g.val.nunique(), st=g.st.max(), op=g.op.min(), cl=g.cl.max(), n=g.size()))
    return e.sort_index()


def quotes(m):
    c = json.loads((D / 'candles.json').read_text(encoding='utf-8')); out = []
    for t, l in c.items():
        for x in l or []:
            a, b, p = x['yes_ask'], x['yes_bid'], x.get('price') or {}
            k = '_dollars' if 'close_dollars' in a else ''
            out.append((t, x['end_period_ts'], f(b.get('close' + k)), f(a.get('close' + k)), f(b.get('open' + k)), f(a.get('open' + k)),
                        f(a.get('low' + k)), f(b.get('high' + k)), f(x.get('volume_fp', x.get('volume')) or 0)))
    return pd.DataFrame(out, columns='t ts bid ask bid_o ask_o ask_lo bid_hi vol'.split()).sort_values(['t', 'ts'])


def fair(e, metals, w0=(0.848, 0, 0), ridge=20, settle_floor=15 * HR, fix=22 * HR, days=None, lagc=0):
    """For each index day and hour 1..23: fair log index and its uncertainty, only from what was known then."""
    L = np.log(e.val.values); d0 = e.index.values; w0 = np.array(w0, float)
    known = np.maximum(e.st.values, d0 + DAY + settle_floor)          # value of day i counts from here
    M = np.array([[at(s, d + fix) for s in metals] for d in d0])      # metals at each day's fixing hour
    X = np.diff(M, axis=0); y = np.diff(L)                            # move i belongs to day i+1
    cu = metals[0]; rows = []; miss = []
    alld = list(d0) + [x for x in (days or []) if x not in set(d0)]
    for d in alld:
        for h in range(1, 24):
            T = d + h * HR
            ok = np.where((known <= T) & (d0 < d))[0]
            if not len(ok): continue
            j = ok[-1]; k = np.array([i for i in ok if i > 0], int) - 1      # rows of X, y that are known now
            if len(k):
                A, b = X[k], y[k]
                v = np.maximum(A.var(0), 1e-8) if len(k) > 5 else np.array([1.5e-2, 1.8e-2, 1.8e-2]) ** 2
                P = np.diag(ridge * v); w = w0 + np.linalg.solve(A.T @ A + P, A.T @ (b - A @ w0)); r = b - A @ w
            else: w, r = w0, np.zeros(0)
            s0 = np.sqrt((10 * 0.006 ** 2 + (r ** 2).sum()) / (10 + len(r)))
            now = np.array([at(s, min(T - lagc, d + fix)) for s in metals])
            F = L[j] + w @ (now - M[j])
            q = cu[(cu.index > T - 20 * DAY) & (cu.index <= T)]; hv = np.diff(q.values).std()
            n = int(np.busday_count(np.datetime64(int(d0[j]), 's').astype('M8[D]'), np.datetime64(int(d), 's').astype('M8[D]')))
            s = np.sqrt(max(n, 1) * s0 ** 2 + (w[0] * hv) ** 2 * max(0, (d + fix - T) / HR))
            rows.append((d, h, T, F, s, n, w[0], w[1], w[2], s0, L[j]))
    return pd.DataFrame(rows, columns='d0 h T F s n w1 w2 w3 s0 last'.split())


def panel(m, q, fr):
    o = []; g = {t: x for t, x in q.groupby('t')}
    fr = {d: x for d, x in fr.groupby('d0')}
    for r in m.itertuples():
        if r.t not in g or r.d0 not in fr or r.typ != 'greater': continue
        x = g[r.t]; z = fr[r.d0]; z = z[(z['T'] > r.op) & (z['T'] <= r.cl)]
        i = np.searchsorted(x.ts.values, z['T'].values, side='right') - 1; ok = i >= 0
        z = z[ok].copy(); i = i[ok]
        z['t'] = r.t; z['K'] = r.K; z['yes'] = {'yes': 1.0, 'no': 0.0}.get(r.res, np.nan); z['bid'] = x.bid.values[i]; z['ask'] = x.ask.values[i]
        z['age'] = (z['T'].values - x.ts.values[i]) / HR; z['vol'] = x.vol.values[i]; o.append(z)
    p = pd.concat(o, ignore_index=True); p['p'] = norm.cdf((p.F - np.log(p.K)) / p.s)
    return p


if __name__ == '__main__':
    m = load(); e = events(m); q = quotes(m); q.to_parquet(D / 'quotes.parquet'); e.to_parquet(D / 'events.parquet'); m.to_parquet(D / 'markets.parquet')
    mt = [yahoo(s) for s in ('HG', 'PA', 'PL')]
    fr = fair(e, mt); fr.to_parquet(D / 'fair.parquet')
    p = panel(m, q, fr); p.to_parquet(D / 'panel.parquet')
    print('markets', len(m), m.typ.value_counts().to_dict(), m.res.value_counts(dropna=False).to_dict(), 'events', len(e), 'max values an event', e.nval.max())
    print('candle rows', len(q), 'panel', p.shape, 'days', p.d0.nunique()); print(fr[fr.h == 23].iloc[::20][['d0', 'n', 'w1', 'w2', 'w3', 's0', 's']].round(4).to_string())
    print('hour of settling (UTC, hours after the index day ends) by month'); hh = (e.st - e.index.values - DAY) / HR
    print(hh.groupby(pd.to_datetime(e.index, unit='s').strftime('%m')).describe().round(1)[['count', 'min', '50%', 'max']].to_string())
