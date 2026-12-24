from sim import *
R=pd.read_pickle('data/all_base.pkl')
for k in('mix/20/4','fm/10/8','fm/20/4','blendp/40/4','pos/20/2','four/20/4'): print(k,st(R[k][R.index.year>=2015]),yrs(R[k]))
l=pd.read_csv('../monthly_sales/returns_tw_sales_publication.csv',parse_dates=['date']).set_index('date').ret
print('lab',st(l),yrs(l),l.index[0],len(l)); c=pd.read_pickle('data/chain_base.pkl')
j=pd.concat([l,c,R['fm/20/4'],R['blendp/40/4'],R['fm/10/8']],axis=1).dropna(); print(j.corr().iloc[0].round(3).tolist()); print(j[j.index.year>=2021].corr().iloc[0].round(3).tolist())
PN=panel(); W=weights(PN); sc=scores(W); tr=[]; run(sc,3,20,4,trades=tr); t=pd.DataFrame(tr,columns=['j','in','out','r']); t['code']=codes[t.j]; t['a']=days[t['in']]; t['b']=days[t.out]; t=t[t.a>='2015']
print(len(t),t.a.nunique(),(t.r>0).mean(),t.r.mean(),t.r.median(),(t.out-t['in']).mean()); print(t.nlargest(14,'r')[['code','a','b','r']].to_string())
# biggest one-day moves of the price panel among traded names
P=pd.DataFrame(PA); m=P.pct_change().values; big=[]
for x in t.itertuples():
    s=m[x[2]:x[3],x[1]]; k=np.nanargmax(np.abs(s)) if len(s) else 0
    if len(s) and abs(s[k])>.115: big.append((x.code,str(days[x[2]+k])[:10],round(s[k],3)))
print('held days beyond the 10% limit',len(big),big[:14])
