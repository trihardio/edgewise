"""Korean day returns past the price limit: how many, how big, and are they errors.   kr_jump.py"""
from lib import *
P = Panel('kr'); R = P.R; t, i = np.where(np.array(R) > .5); a = np.array(P.A)[t, i]; v = np.array(R)[t, i]; o = np.argsort(-v); print('above +50%:', len(t), 'above +200%:', int((v > 2).sum()), 'by year', pd.Series(P.dates[t].year).value_counts().sort_index().to_dict())
for k in o[:12]: x, y = t[k], i[k]; print(P.codes[y], P.names.name[y], P.dates[x].date(), 'return %.0f%%' % (100 * v[k]), 'close before', P.C[x - 1, y], 'open', P.O[x, y], 'close', P.C[x, y], 'market value before and after, bn', round(P.M[x - 1, y] / 1e9), round(P.M[x, y] / 1e9))
