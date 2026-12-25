import rebuild as b, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
W='scripts/research/round23/wildcard/'
r,pk,V=b.book(1); t=r.sum(1)
lab=pd.read_csv(W+'returns_fix_clock.csv',index_col=0,parse_dates=True).ret
j=pd.concat([t,lab],axis=1,keys=['me','lab'])['2009':].dropna(); print('corr daily',round(j.corr().iloc[0,1],3),'sum%',(j.sum()*100).round(2).to_dict(),'n',len(j), 'lab last',lab.index[-1].date()); b.stats(lab,'lab file')
d=(j.me-j.lab)*1e4; print('biggest gaps bp',{str(k.date()):(round(j.me[k]*1e4,1),round(j.lab[k]*1e4,1)) for k in d.abs().nlargest(8).index})
only=((j.me!=0)!=(j.lab!=0)); print('days only one trades',int(only.sum()),'me only',int(((j.me!=0)&(j.lab==0)).sum()), [str(x.date()) for x in j.index[(j.me==0)&(j.lab!=0)][:12]],[str(x.date()) for x in j.index[(j.me!=0)&(j.lab==0)][:12]])
# order placed 1 minute later than planned, choice unchanged
r1,_,V1=b.book(1,shift=1)
def fixed(V,pk,K,n): 
    X=V[K].fillna(0).values; w=np.zeros(X.shape)
    for y,o in pk[n].items():
        if o: w[np.ix_(b.yr==y,o)]=1/len(o)
    return pd.Series((X*w).sum(1),index=b.days)
late=t-r.long-r.short+fixed(V1,pk,'L','long')+fixed(V1,pk,'S','short'); b.stats(late,'turn one minute late, same choice'); b.stats((t+late)/2,'turn 30 s late (halfway)')
r0,_,V0=b.book(1,turn=('09:54',)); b.stats(r0.sum(1),'turn always planned 09:54'); r0,_,_=b.book(1,turn=('09:55',)); b.stats(r0.sum(1),'turn always 09:55')
r2,_,_=b.book(1,ent_exit=('10:05','10:10','10:15','10:20','10:30','10:45','11:00','11:30','12:00')); x=r2.sum(1); b.stats(x,'exits up to noon allowed'); print(b.years(x)); print('31 Oct 2011',round(x['2011-10-31']*1e4),'base',round(t['2011-10-31']*1e4))
r3,_,_=b.book(1,src='duka') ; b.stats(r3.sum(1)['2015':],'Dukascopy pay+hol prices 2015+','2015-01-01'); b.stats(t,'same span, mine','2015-01-01')
# worst case: one-pip-type spreads
for add in (0.25,0.5,0.75,1.0):
    q=b.COMM; b.COMM=q+add*1e-4; ra,_,_=b.book(1); s=ra.sum(1); c=b.stats(s,f'+{add} bp a round trip'); b.COMM=q
print('no best year', round(np.mean([x for y,x in ((y,g.sum()*100) for y,g in t['2009':].groupby(t['2009':].index.year)) if y!=2020]),2))
