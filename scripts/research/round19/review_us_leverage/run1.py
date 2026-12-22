from checks import *
R,D=parts(); T=(R+D)/2; E=book(T*3); S='2004'
lab=pd.read_csv('../us_leverage/returns_leveraged_engine_A.csv',index_col=0,parse_dates=True).ret; show('lab A',lab)
show('mine fixed',run(E)[S:]); r=acct(E); show('mine share account',r[S:]); print('turnover/yr',round(acct.turn/ (len(idx)/252)))
show('  2x cost',acct(E,.001)[S:]); show('  4x cost (0.2%)',acct(E,.002)[S:]); show('  idle cash earns 0',acct(E,cashmul=0)[S:])
show('  next close fill',run(E,fill='close',lag=1)[S:]) if False else None
# midpoint of open and close = half of intraday move earned
half=acct(E,fo=(1+FO)*(1+FI/2)-1,fi=(1+FI)/(1+FI/2)-1); show('  fill halfway open-close',half[S:])
fc=(1+FO)*(1+FI)-1; show('  fill at next close',acct(E,fo=fc,fi=FI*0)[S:])
# synthetic open split: the fund's own first print replaced by 3x the ETF's gap
so=pd.DataFrame({t:LEV[t]*ON[t] for t in A}); show('  fund open = L x ETF gap',acct(E,fo=so,fi=(1+fc)/(1+so)-1)[S:])
show('same exposure in 1x',run(E,lev=False)[S:])
for n,(a,b) in {'2004-09 (built funds)':('2004','2009'),'2010-26 (real funds)':('2010','2026'),'2010-17':('2010','2017'),'2018-26':('2018','2026')}.items(): show(n,r[a:b])
x=r[S:]; top=x.sort_values(ascending=False); 
for k in(10,20): y=x.copy(); y[top.index[:k]]=0; show(f'without best {k} days',y)
r[S:].rename('ret').rename_axis('date').to_csv('data/A_fixed_share.csv')
