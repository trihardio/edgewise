"""Korean blank-cheque companies (SPACs): cash sits in trust near the 2,000 won issue price, so a price at or under it has a floor and a free ticket on a merger.
Buy at the next open when close / issue price <= buy; sell at the next open when >= sell, when the name stops being a SPAC, or at the last price if it is wound up."""
from lib import *
def load():
    P = Panel('kr'); S = pd.read_parquet(P.p / 'spac.parquet'); j = np.searchsorted(P.codes, S.Code); x = {k: np.array(getattr(P, k)[:, j], dtype='float64') for k in 'COHLRA'}
    a, b = P.dates.get_indexer(S.a), P.dates.get_indexer(S.b); first = np.argmax(np.isfinite(x['C']), 0)
    return P, S, j, x, a, b, first
def run(P, S, x, a, b, first, buy, sell, slots=40, y0=2011, y1=2026, cost_x=1.0, minage=1, part=0.10, acct=1.3e8, rest=0.0, maxage=9999, trace=None):
    """cash part earns `rest` a year. Money per name is 1/slots, never above `part` of the 20-day median traded value on a `acct` won account."""
    C, O, H, L, R, A = (x[k] for k in 'COHLRA'); T = len(P.dates); t0, t1 = P.dates.searchsorted(pd.Timestamp(f'{y0}-01-01')), P.dates.searchsorted(pd.Timestamp(f'{y1 + 1}-01-01'))
    med = pd.DataFrame(A).rolling(20, min_periods=3).median().to_numpy(); unit = np.where(C[np.minimum(first, T - 1), range(C.shape[1])] > 5000, 5, 1)  # some large ones came at 10,000 won
    iss = 2000.0 * unit; last = np.where(np.isfinite(C).any(0), T - 1 - np.argmax(np.isfinite(C)[::-1], 0), 0); cash, val, ent, eq, tr = 1.0, {}, {}, [], []
    for t in range(max(t0, 21), t1):
        d = P.dates[t]; cash *= 1 + rest / 250
        for i in list(val):
            if t > last[i]: v = val.pop(i); e = ent.pop(i); cash += v * .999; tr.append((e[0], t, i, v * .999 / e[1] - 1, 'gone')); continue
            r = R[t, i] if np.isfinite(R[t, i]) else 0; ok = O[t, i] > 0 and A[t, i] > 0; g = (1 + r) * O[t, i] / C[t, i] if ok else 1.0; val[i] *= g; rest_ = (1 + r) / g
            why = 'pop' if C[t - 1, i] >= sell * iss[i] else 'merged' if t - 1 > b[i] else ''
            if why and ok and not (H[t, i] == L[t, i] and g < .9):
                v = val.pop(i); e = ent.pop(i); n = v * (1 - (COMM['kr'] + sell_tax('kr', d) + tick('kr', O[t, i], d) / O[t, i]) * cost_x); cash += n; tr.append((e[0], t, i, n / e[1] - 1, why))
            else: val[i] *= rest_
        E = cash + sum(val.values()); px = C[t - 1] / iss
        for i in np.where((a <= t - 1) & (t - 1 <= b) & (px <= buy) & (t - 1 - first >= minage) & (t - 1 - first <= maxage) & (O[t] > 0) & (A[t] > 0))[0][np.argsort(px[np.where((a <= t - 1) & (t - 1 <= b) & (px <= buy) & (t - 1 - first >= minage) & (t - 1 - first <= maxage) & (O[t] > 0) & (A[t] > 0))[0]])]:
            if i in val or len(val) >= slots or cash <= 1e-6: continue
            if O[t, i] > (buy + .005) * iss[i]: continue  # a limit order: no chasing
            z = min(E / slots, cash, part * np.nan_to_num(med[t - 1, i]) / acct)
            if z < E / slots * .1: continue
            cash -= z; val[i] = z * (1 - (COMM['kr'] + tick('kr', O[t, i], d) / O[t, i]) * cost_x) * C[t, i] / O[t, i]; ent[i] = (t, z)
        eq.append(cash + sum(val.values()))
        if trace is not None: trace.append(len(val))
    s = pd.Series(eq, P.dates[max(t0, 21):t1]).pct_change().fillna(0); return s, pd.DataFrame(tr, columns=['ein', 'eout', 'i', 'ret', 'why'])
if __name__ == '__main__':
    P, S, j, x, a, b, first = load(); print(len(S), 'names'); y0 = max(2011, P.dates[0].year); n = 0
    for buy in (.99, 1.0, 1.01, 1.03):
        for sell in (1.05, 1.1, 1.2, 1.5, 9):
            tc = []; s, tr = run(P, S, x, a, b, first, buy, sell, y0=y0, trace=tc); n += 1
            print(buy, sell, stats(s), 'held', round(np.mean(tc), 1), 'trades', len(tr), 'win', round(100 * (tr.ret > 0).mean()), 'avg %', round(100 * tr.ret.mean(), 2), tr.why.value_counts().to_dict(), years(s), flush=True)
    log('korean spac floor', n)
