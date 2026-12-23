"""Event battery over the whole history, one line per event and period.  ev3.py <mkt> <min traded value> <y0-y1> [<y0-y1> ...]
net = after costs, ex = above the average stock over the same days, t = by day of event."""
from ev import *
mkt, amin = sys.argv[1], float(sys.argv[2]); n = 0; HS = (5, 20, 60)
for blk in sys.argv[3:]:
    y0, y1 = map(int, blk.split('-')); s = Ev(mkt, amin, y0 - 1, y1); P = s.P; T = len(P.dates); lo = P.dates.searchsorted(pd.Timestamp(f'{y0}-01-01'))
    liq = (s.a20 >= amin) & (s.age > 60) & s.ok; print('=====', mkt, blk, 'names a day', int(liq[lo:].sum(1).mean()), flush=True)
    prev = lambda m, k=1: np.vstack([np.zeros((k, P.n), bool), m[:-k]]); clv = np.where(s.ok & ~s.HL, (s.C - np.array(P.L)) / (np.array(P.H) - np.array(P.L)), .5).astype('float32'); shock = s.A / s.a20
    PL = pd.DataFrame(np.where(s.listed, s.PA, np.nan)); hi250 = PL.rolling(250, min_periods=120).max().to_numpy('float32'); r5 = s.PA / np.vstack([np.full((5, P.n), np.nan), s.PA[:-5]]) - 1; r60 = s.PA / np.vstack([np.full((60, P.n), np.nan), s.PA[:-60]]) - 1
    v60 = pd.DataFrame(np.where(s.listed, s.r, np.nan)).rolling(60, min_periods=30).std().to_numpy('float32'); q20 = np.nanquantile(np.where(liq, v60, np.nan), .3, axis=1)[:, None]; newhi = s.PA >= hi250 * .9999; anyhi = pd.DataFrame(prev(newhi)).rolling(60, min_periods=1).max().to_numpy() > 0
    halt = pd.DataFrame(~s.ok & s.listed).rolling(5).sum().to_numpy() >= 5; dead5 = prev(halt) & s.ok & (s.age > 60)
    E = {'news jump 8%+, 5x money, strong close': (s.r >= .08) & (shock >= 5) & (clv >= .8), 'same, in a quiet stock': (s.r >= .08) & (shock >= 5) & (clv >= .8) & (v60 <= q20), 'jump 8%+ faded (close low)': (np.array(P.H) / s.base - 1 >= .08) & (clv <= .2) & (shock >= 3),
         'limit-up size jump 14.5%+': s.r >= .145, 'fall 10%+ in a day': (s.r <= -.10), 'fall 10%+, 5x money, close high': (s.r <= -.07) & (shock >= 5) & (clv >= .6), 'fall 20%+ in 5 days': (r5 <= -.2) & ~prev(r5 <= -.2), 'fall 40%+ in 60 days': (r60 <= -.4) & ~prev(r60 <= -.4),
         'first year high in 60 days': newhi & ~anyhi & (s.age > 250), 'same, 3x money': newhi & ~anyhi & (s.age > 250) & (shock >= 3), 'same, quiet stock': newhi & ~anyhi & (s.age > 250) & (v60 <= q20), 'money 5x, price flat': (shock >= 5) & (np.abs(s.r) < .01), 'money dries up (0.2x) at year high': (shock <= .3) & (s.PA >= hi250 * .97) & (s.age > 250),
         'back after 5+ quiet days': dead5}
    for a in (1, 20, 60, 120, 240): E[f'listed for {a} sessions'] = (s.age == a) & (np.arange(T)[:, None] > a + 5)
    for k, m in E.items():
        free = 'listed' in k or 'back' in k; t, i = np.where(m if free else m & liq); q = (t < T - 1) & (t >= lo); t, i = t[q], i[q]; n += 1
        if len(t) < 30: print(f'{k:38s} n {len(t)}'); continue
        if len(t) > 60000: z = np.random.default_rng(0).choice(len(t), 60000, False); t, i = t[z], i[z]
        k0 = s.ok[t + 1, i] & ~(s.HL[t + 1, i] & (np.abs(s.gap[t + 1, i]) > .05)); b, i = t[k0] + 1, i[k0]; c = 2 * COMM[mkt] + sell_tax(mkt, P.dates[T // 2]) + 2 * tick(mkt, s.O[b, i], P.dates[T // 2]) / s.O[b, i]; out = []
        for h in HS:
            e = np.minimum(b + h, T - 1); g = np.clip(s.xo[e, i] / s.PO[b, i] - 1, -1, 5); x = g - s.bench(h)[b]; dy = pd.Series(x).groupby(b).mean(); out.append(f'{h}d net {100 * (g - c).mean():6.2f} ex {100 * x.mean():6.2f} t {dy.mean() / dy.std() * len(dy) ** .5:5.1f}')
        print(f'{k:38s} n {len(b):6d} days {len(set(b)):5d} cost {100 * c.mean():.2f} | ' + ' | '.join(out), flush=True)
    del s, P, E
log(f'{mkt} event battery {" ".join(sys.argv[3:])}', n)
