"""Korean preferred against common shares of the same company. Codes share the first five digits; the common ends in 0. Long only: hold whichever of the two is cheap
against its own past, one slot a pair. The question is what the switching adds over holding both halves.   kr_pref.py"""
from lib import *
P = Panel('kr', 2005); codes = P.codes.astype(str); T = len(P.dates); C, O, R, A = P.C, P.O, P.R, P.A; pos = {c: k for k, c in enumerate(codes)}
pr = [(pos[c[:5] + '0'], k) for c, k in pos.items() if c[-1] != '0' and c[:5] + '0' in pos and len(c) == 6]; print('pairs', len(pr)); AM = 1e8; n = 0; rows = {}
def leg(k):
    r = np.nan_to_num(np.array(R[:, k], dtype=float)); c, o, a = (np.array(x[:, k], dtype=float) for x in (C, O, A)); ok = (o > 0) & (a > 0); g = np.where(ok, (1 + r) * o / c - 1, r); d = np.where(ok, c / np.where(o > 0, o, 1) - 1, 0); return r, c, o, ok, g, d, pd.Series(np.where(np.isfinite(c), a, np.nan)).rolling(60, min_periods=30).median().to_numpy()
legs = []
for a, b in pr:
    la, lb = leg(a), leg(b); li = np.nan_to_num(np.minimum(la[6], lb[6])) >= AM;
    if li.sum() > 500: legs.append((a, b, la, lb, li))
print('pairs with both sides trading', len(legs), 'a day', round(np.mean([l[4].mean() for l in legs]) * len(legs), 1), flush=True)
def run(look, zin, cx=1.0):
    """state +1 = hold the preferred, -1 = hold the common, 0 = half and half; changes at the next open. Return of the switch less half and half."""
    ex, wt, tot = np.zeros(T), np.zeros(T), np.zeros(T); tr = 0
    for a, b, la, lb, li in legs:
        s = np.log1p(la[0]).cumsum() - np.log1p(lb[0]).cumsum(); s = pd.Series(s); z = ((s - s.rolling(look).mean()) / s.rolling(look).std()).to_numpy()  # high: the preferred has lagged the common
        st = np.where(z > zin, 1., np.where(z < -zin, -1., np.nan)); st = pd.Series(st).ffill().fillna(0).to_numpy() * li; st[~np.isfinite(z)] = 0
        w = np.zeros(T); w[1:] = st[:-1]; ok = la[3] & lb[3]
        for t in np.where((w[1:] != w[:-1]) & ~ok[1:])[0]: w[t + 1] = w[t]  # one side halted: wait
        prev = np.append(0, w[:-1]); act = np.append(False, li[:-1]); on = prev * (lb[4] - la[4]) / 2; intr = w * (lb[5] - la[5]) / 2
        ck = [2 * COMM['kr'] + .002 + (tick('kr', x[2]) / np.where(x[2] > 0, x[2], np.nan)) for x in (la, lb)]; cost = np.abs(w - prev) / 2 * np.nan_to_num(ck[0] + ck[1]) / 1 * cx; e = on + intr - cost; base = (la[0] + lb[0]) / 2
        ex += np.where(act, e, 0); tot += np.where(act, base + e, 0); wt += act; tr += (w != prev).sum()
    q = wt >= 5; return pd.Series(np.where(q, ex / np.maximum(wt, 1), 0), P.dates), pd.Series(np.where(q, tot / np.maximum(wt, 1), 0), P.dates), tr
for look in (20, 60, 120, 250):
    for zin in (1., 1.5, 2., 2.5):
        e, tt, tr = run(look, zin); e, tt = e['2007':], tt['2007':]; n += 1; rows[f'{look}_{zin}'] = tt; h = np.array_split(e, 3); print(look, zin, 'switch adds', stats(e), 'thirds', [round(24500 * x.mean(), 1) for x in h], '2x', stats(run(look, zin, 2)[0]['2007':])['cagr'], '| whole', stats(tt), 'switches a pair a year', round(tr / len(legs) / (T / 245), 1), flush=True)
s, pk = rolling(rows, 2011); print('ROLLING', stats(s), years(s), pk); log('korean preferred switch', n); pd.DataFrame(rows).to_parquet(D / 'pref_kr.parquet')
