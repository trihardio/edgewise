"""The biggest position months of the Taiwan books against Yahoo's adjusted prices, to catch splits and data faults.   tw_big.py"""
from tw2 import *
for board, y0 in (('sii', 2004), ('otc', 2012)):
    b = B2(board, y0, 2026); L = {}
    for v in ((10, 2), (10, 4), (20, 4), (40, 2)):
        for t, c, r in b.book(b.S['mix'], *v, detail=True)[2]: L[(t, c)] = r
    z = sorted(L.items(), key=lambda q: -abs(q[1]))[:400]; n, off, rows = 0, 0, []
    for (t, c), r in z:
        f = D / f'tw/yahoo/{b.codes[c]}.parquet'
        if t >= len(b.ms) - 1 or not f.exists(): continue
        x = pd.read_parquet(f); a, e = pd.Timestamp(b.d2[t]), pd.Timestamp(b.d2[t + 1])
        if a not in x.index or e not in x.index: continue
        o = lambda d: x.o[d] * x.a[d] / x.c[d]; y = o(e) / o(a) - 1; n += 1
        if abs((1 + r) / (1 + y) - 1) > .05: off += 1; rows.append(f'{b.codes[c]} {b.ms[t]} ours {100 * r:.0f}% yahoo {100 * y:.0f}%')
    print(board, 'largest moves checked', n, 'more than 5% apart', off); print('  ', '; '.join(rows[:25])); print('   top', [(str(b.codes[c]), b.ms[t], round(100 * r)) for (t, c), r in z[:14]])
