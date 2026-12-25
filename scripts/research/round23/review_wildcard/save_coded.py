import rebuild as b, pandas as pd, warnings; warnings.filterwarnings('ignore')
b.SETS.clear(); b.SETS['all']=[5,10,15,20,25,0]
def go():
    r,pk,V=b.book(1); r['long']=b.top(V['L'],3,2009,2026)[0]; r['short']=b.top(V['S'],3,2009,2026)[0]; return r.sum(1)
t=go(); b.stats(t,'as coded'); t['2009':'2026-12-11'].rename('ret').rename_axis('date').to_csv(b.R+'../returns_fix_clock_as_coded.csv',float_format='%.8f')
for a in (.25,.5,1.): b.COMM=(.6+a)*1e-4; b.stats(go(),f'+{a} bp a round trip')
