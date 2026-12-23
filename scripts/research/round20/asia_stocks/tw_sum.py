"""Side by side: the two Taiwan chains, half in each, the 200-day version, TAIEX, and the chance of losing half in five years (blocks of 21 days drawn again).   tw_sum.py"""
from lib import *
rd = lambda n: pd.read_csv(B / f'returns_{n}.csv', index_col=0, parse_dates=True).ret; a, o = rd('tw_sales_main'), rd('tw_sales_tpex'); x = pd.read_parquet(D / 'idx_asia.parquet').taiwan.pct_change().reindex(a.index).fillna(0); h = ((a + o) / 2)['2015':].dropna(); rng = np.random.default_rng(0)
def half(s, L=1.0):
    v = L * s.to_numpy() - (L - 1) * .05 / 245; n = 0
    for _ in range(2000): i = (rng.integers(0, len(v) - 21, 59)[:, None] + np.arange(21)).ravel(); e = np.cumprod(1 + np.maximum(v[i], -.99)); n += (e / np.maximum.accumulate(np.append(1, e))[1:]).min() <= .5
    return round(n / 20, 1)
for n, s in dict(main=a, tpex=o, half_half=h, main_200d=rd('tw_sales_main_200d'), tpex_200d=rd('tw_sales_tpex_200d'), taiex=x, taiex_2015=x['2015':]).items(): print(f'{n:11s}', stats(s), 'fall of half within 5 years', half(s), '% | up days', round(100 * (s > 0).mean()), 'up months', round(100 * ((1 + s).resample('ME').prod() > 1).mean()), years(s))
print('main against tpex, daily', round(a['2015-02':].corr(o), 2), '| main against TAIEX', round(a.corr(x), 2), '| 1.5x with 5% financing', stats(1.5 * a - .5 * .05 / 245), half(a, 1.5))
sc = a.std() / x.std(); print('TAIEX at the same swings (plus 3.5% dividends)', stats(sc * (x + .035 / 245) - max(0, sc - 1) * .03 / 245))
sc = o.std() / x['2015-02':].std(); print('TAIEX at TPEx swings, 2015 on', stats(sc * (x['2015':] + .035 / 245) - max(0, sc - 1) * .03 / 245))
for n, s, w in (('main', a, 2009), ('tpex', o, 2020)): print(n, 'without', w, stats(s[s.index.year != w]))
z = a['2015':]; y = x['2015':]; sc = z.std() / y.std(); print('main from 2015', stats(z), 'TAIEX same swings', stats(sc * (y + .035 / 245) - max(0, sc - 1) * .03 / 245)); z = a[:'2014']; y = x[:'2014']; sc = z.std() / y.std(); print('main to 2014', stats(z), 'TAIEX same swings', stats(sc * (y + .035 / 245) - max(0, sc - 1) * .03 / 245))
