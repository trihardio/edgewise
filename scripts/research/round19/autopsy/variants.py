from replay import *
a=load(); V={'as planned (2R hold)':{},'reverse, mirrored 2R/1R':dict(rev=True),'reverse exact (swap stop,target)':dict(rev=True,exact=True),
'market at once':dict(entry='market'),'market at once, reverse':dict(entry='market',rev=True),'market reverse exact':dict(entry='market',rev=True,exact=True),
'maker fees 2bps':dict(maker=True),'maker, needs trade-through 5bps':dict(maker=True,through=.0005),
'all long (at limit fill)':dict(side=1),'all short (at limit fill)':dict(side=-1),'market all short':dict(entry='market',side=-1),'market all long':dict(entry='market',side=1),
'tp1':dict(tp=1),'tp3':dict(tp=3),'tp5':dict(tp=5),'no tp 72h':dict(tp=None),'sl0.5':dict(sl=.5),'sl2 tp2':dict(sl=2),'sl3 tp3':dict(sl=3,tp=3),
'time 1h':dict(tp=None,sl=99,tmax=1),'time 4h':dict(tp=None,sl=99,tmax=4),'time 24h':dict(tp=None,sl=99,tmax=24),'time 72h':dict(tp=None,sl=99,tmax=72),
'mkt time 1h':dict(entry='market',tp=None,sl=99,tmax=1),'mkt time 4h':dict(entry='market',tp=None,sl=99,tmax=4),'mkt time 24h':dict(entry='market',tp=None,sl=99,tmax=24),'mkt time 24h rev':dict(entry='market',tp=None,sl=99,tmax=24,rev=True),'mkt time 72h':dict(entry='market',tp=None,sl=99,tmax=72)}
out={};rows=[]
for n,k in V.items():
    r=run(a,**k); out[n]=r
    for g in ('lim_intra','lim_swing','ict'):
        x=r[a.grp==g]; rows.append(dict(v=n,g=g,**summ(x,a)))
        if g=='lim_intra':
            rows.append(dict(v=n,g='L_long',**summ(x[a.side[x.index]=='long'],a))); rows.append(dict(v=n,g='L_short',**summ(x[a.side[x.index]=='short'],a)))
d=pd.DataFrame(rows); d.to_csv(H/'data/variants.csv',index=False); pd.DataFrame(out).assign(id=a.id).to_parquet(H/'data/variants.parquet')
d['c']=d.R.map('{:+.2f}'.format)+' ('+d.t.map('{:.1f}'.format)+') n'+d.n.astype(str)
print(d.pivot(index='v',columns='g',values='c').reindex(V).to_string())
