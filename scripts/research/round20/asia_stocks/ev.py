"""Event studies: buy at the open of day b, sell at the open h sessions later, against the average stock over the same days. Costs charged once at the end."""
from lib import *
class Ev:
    def __init__(s, mkt, amin, y0=None, y1=None):
        P = s.P = Panel(mkt, y0, y1); T = len(P.dates); s.m = mkt
        C, O, R, A, H, L = [np.array(getattr(P, k), dtype='float32') for k in 'CORAHL']; s.C, s.O, s.A = C, O, A
        s.r = np.where(np.isfinite(R), R, 0).astype('float32'); s.R = R; s.listed = np.isfinite(C); s.PA = np.exp(np.cumsum(np.log1p(np.clip(s.r, -.99, None)), 0)).astype('float32'); s.r[~s.listed] = 0
        ok = (O > 0) & (A > 0); s.ok = ok; s.gap = np.where(ok, (1 + s.r) * O / C - 1, 0).astype('float32')
        PO = np.where(ok, s.PA * O / C, np.nan); s.PO = PO.astype('float32'); s.HL = (H == L)
        s.xo = pd.DataFrame(s.PO).bfill(limit=120).to_numpy('float32'); s.xo = np.where(np.isfinite(s.xo), s.xo, s.PA[-1])  # exit at the next open that trades, else at the last price
        s.a20 = pd.DataFrame(np.where(s.listed, A, np.nan)).rolling(20, min_periods=5).median().to_numpy('float32'); s.amin = amin
        s.age = np.cumsum(s.listed, 0); s.base = np.where(np.isfinite(R), C / (1 + R), np.nan); s.uni = {}
    def bench(s, h):
        if h not in s.uni:
            u = np.vstack([np.zeros((1, s.P.n), bool), (s.a20[:-1] >= s.amin)]) & s.ok; e = np.minimum(np.arange(len(s.P.dates)) + h, len(s.P.dates) - 1)
            x = np.where(u, np.clip(s.xo[e] / s.PO - 1, -.95, 3), np.nan); s.uni[h] = np.nanmean(x, 1)
        return s.uni[h]
    def study(s, b, i, name, hs=(1, 2, 3, 5, 10, 20, 40, 60), lim=None, show=True):
        """b: day of the buy (index), i: stock"""
        k = s.ok[b, i] & ~(s.HL[b, i] & (np.abs(s.gap[b, i]) > .05)) & (s.gap[b, i] < (.29 if lim is None else lim)); b, i = b[k], i[k]; T = len(s.P.dates); res = []
        d = s.P.dates[b]; cost = np.array([2 * COMM[s.m] + sell_tax(s.m, x) for x in d]) + 2 * np.array([tick(s.m, o, x) / o for o, x in zip(s.O[b, i], d)]).reshape(-1)
        for h in hs:
            e = np.minimum(b + h, T - 1); g = np.clip(s.xo[e, i] / s.PO[b, i] - 1, -1, 5); n = g - cost; x = g - s.bench(h)[b]; day = pd.Series(x).groupby(d).mean()
            res.append((h, len(b), len(day), 100 * g.mean(), 100 * n.mean(), 100 * np.median(n), 100 * (n > 0).mean(), 100 * x.mean(), day.mean() / day.std() * len(day) ** .5 if len(day) > 2 else np.nan))
        r = pd.DataFrame(res, columns='h n days gross net med win excess t'.split()).round(2)
        if show: print('##', name, 'cost %.2f' % (100 * cost.mean())); print(r.to_string(index=False))
        return b, i, cost
    def by_year(s, b, i, cost, h):
        e = np.minimum(b + h, len(s.P.dates) - 1); g = np.clip(s.xo[e, i] / s.PO[b, i] - 1, -1, 5); n = pd.Series(g - cost, s.P.dates[b]); x = pd.Series(g - s.bench(h)[b], s.P.dates[b])
        print('  by year net% (n), excess%:', ' '.join(f'{y}:{100 * v.mean():.1f}({len(v)}),{100 * x[x.index.year == y].mean():.1f}' for y, v in n.groupby(n.index.year)))
