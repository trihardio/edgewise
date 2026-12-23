"""What the two Taiwan books hold after the last signal, and which version the yearly choice takes for the coming year. To run it live each month after the 11th:
dl_ext.py (fetches the month's two sessions and the new sales page; delete the month's pair_/opair_ and last rev_ files first), tw_rev.py, tw_rev.py otc, then this.   tw_live.py"""
from tw2 import *
for board, y0, c0 in (('sii', 2004, 2007), ('otc', 2012, 2015)):
    b = B2(board, y0, 2026); f = np.where(np.isfinite(b.S['sue']).sum(1) > 100)[0][0]; V = [(c, K, k) for c in ('sue', 'sales', 'mix') for K in (10, 20, 40) for k in (1, 2, 4)]; R = pd.DataFrame({f'{c}_{K}_{k}': b.book(b.S[c], K, k) for c, K, k in V}).iloc[f:]; sh = (R.mean() / R.std()).sort_values(ascending=False); c, K, k = sh.index[0].split('_')
    print(board, 'version for 2027:', sh.index[0], '| next best', sh.index[1:4].tolist()); t = len(b.ms) - 1; X = b.X[b.X.m == b.ms[t]].set_index('code'); lg = b.book(b.S[c], int(K), int(k), detail=True)[2]; s = pd.Series(b.S[c][t], b.codes)
    print('  signal', str(X.d1.dropna().iloc[0])[:10], 'orders', str(X.d2.dropna().iloc[0])[:10]); print('  holds', '; '.join(f'{b.codes[j]} {X.name.get(b.codes[j])} score {s[b.codes[j]]:.2f} open {X.open.get(b.codes[j])}' for q, j, _ in lg if q == t))
