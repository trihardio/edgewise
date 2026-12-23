"""Vietnam score book: doubled costs, bigger stocks, without its best year, and daily returns of the yearly chain.   vn_check.py"""
from lib import *; from book import plans, market
P = Panel('vn'); s0 = pd.read_parquet(D / 'score_vn.parquet'); X = pd.read_parquet(D / 'books_vn_all.parquet'); s, pk = rolling(X, 2014); print('chain', stats(s), years(s), 'without 2021', stats(s[s.index.year != 2021])); s.index.name = 'date'; s.rename('ret').to_csv(B / 'returns_vn_score.csv')
for am in (1e9, 5e9, 2e10):
    S = s0[s0.a20 >= am]; mk = market(P, am); mk = mk[mk.index >= '2014']
    for cx in (1, 2): r = sim(P, plans(S, 20, 3, 4), slots=20, cost_x=cx)['2014':]; print(f'20 names, traded value from {am / 1e9:.0f}bn dong, costs x{cx}', stats(r), years(r), '| list', stats(mk)['cagr'], 'names a week', round(S.groupby('w').size().mean()), flush=True)
log('vietnam checks', 5)
