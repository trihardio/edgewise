"""Practical checks of the Taiwan book mix_10_4 on both boards: fills at the close, whole lots of 1,000 on a small account, a per-order minimum fee, worse ticks, and the list of the last signal.   tw5.py"""
from tw2 import *
b = B2('both', 2004, 2026); f = np.where(np.isfinite(b.S['sue']).sum(1) > 100)[0][0]; S = b.S['mix']; K, kp = 10, 4; cut = lambda s: s['2007':]; X = b.X
def line(n, s, e=''): print(f'{n:46s}', st(cut(s)), e, flush=True)
base = b.book(S, K, kp); line('mix_10_4, both boards', base, years(cut(base))); line('  last ten years', base['2017':]); r0, c0 = b.ret.copy(), b.can.copy(); c2 = b.grid(X.close2); q = c2 / b.open_; nx = np.vstack([q[1:], np.full((1, q.shape[1]), np.nan)]); b.ret = np.where(b.gone, r0, (1 + r0) / q * np.where(np.isfinite(nx), nx, 1) - 1)
line('  bought and sold at the close of the day', b.book(S, K, kp)); b.ret = r0; line('  half a percent worse on every fill', b.book(S, K, kp, extra=.005))
for acct in (2e5, 5e5, 1e6, 3e6):
    b.can = c0 & (b.open_ * 1000 <= acct / K); line(f'  lots of 1,000 only, TWD {acct:,.0f}', b.book(S, K, kp), f'buyable {np.nanmean(b.can[f:][np.isfinite(S[f:])]):.0%} (money left over by rounding down is not counted)')
b.can = c0; _, turn, lg = b.book(S, K, kp, detail=True); orders = 2 * 12 * K * turn[f:].mean(); print(f'orders a year {orders:.0f}, months a name is held {1 / turn[f:].mean():.1f}'); print('cost of a TWD 100 minimum fee, points a year:', {f'{a:,}': round(100 * orders * max(0, 100 - .001 * a / K) / a, 1) for a in (200000, 500000, 1000000, 3000000)})
for lo, hi in ((2007, 2011), (2012, 2016), (2017, 2021), (2022, 2026)): z = base[str(lo):str(hi)]; l = b.list_(None)[str(lo):str(hi)]; print(lo, hi, st(z), 'list', st(l))
sh = np.mean([b.codes[c] in set(pd.read_parquet(D / 'tw_month_otc.parquet', columns=['code']).code) for t, c, _ in lg if b.ms[t] >= '2012']); print(f'share of positions in names that have been on TPEx: {sh:.0%}')
t = len(b.ms) - 1; nm = X[X.m == b.ms[t]].set_index('code'); hold = [(b.codes[c], nm.name.get(b.codes[c], '?'), nm.close.get(b.codes[c]), nm.open.get(b.codes[c])) for tt, c, _ in lg if tt == t]; print('signal', str(nm.d1.iloc[0])[:10], 'buy', str(nm.d2.iloc[0])[:10], hold)
log('taiwan practical checks', 7)
