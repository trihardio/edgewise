"""Attacks on my own rebuild and on the lab's repaired series."""
from sim import *; import json,glob
f=lambda x:'%s/%s/%s'%tuple(float(v) for v in st(x))
part=sys.argv[1]
c=pd.read_pickle('data/chain_base.pkl'); a=pd.read_pickle('data/all_base.pkl'); fx=pd.read_pickle('data/fixlab_all.pkl'); lab=pd.read_csv('../monthly_sales/returns_tw_sales_publication.csv',parse_dates=['date']).set_index('date').ret
if part=='1':
    j=json.load(open('../../round20/review_asia_stocks/data/y_0050.TW.json'))['chart']['result'][0]; ix=pd.to_datetime(np.array(j['timestamp'])+8*3600,unit='s').normalize(); b=pd.Series(j['indicators']['adjclose'][0]['adjclose'],index=ix).dropna().astype(float); b=b[~b.index.duplicated()]; b=b.pct_change()
    print('0050 last bar',b.index[-1])
    for n,x in(('mine',c),('lab repaired',fx),('lab',lab)):
        z=pd.concat([x,b],axis=1,keys=['s','b']).dropna(); z=z[z.b.abs()<.2]; be=z.cov().iloc[0,1]/z.b.var(); al=z.s-be*z.b
        print(n,f(x),yrs(x),'| corr with lab',round(x.corr(lab),3)); print('   without best year',f(x[x.index.year!=max(range(2015,2027),key=lambda Y:(1+x[x.index.year==Y]).prod())]),'| beta %.2f alpha %.1f%% t %.1f'%(be,al.mean()*24400,al.mean()/al.std()*len(al)**.5),'| 0050',f(z.b),'at book swings',f(z.b*z.s.std()/z.b.std()))
        for y0 in(2021,2024): w=z[z.index.year>=y0]; print('   since',y0,'book',f(w.s),'0050',f(w.b),'total %.0f%% against %.0f%%'%(((1+w.s).prod()-1)*100,((1+w.b).prod()-1)*100))
    k6=[k for k in a if k.split('/')[0] in('sue','four','mix')]; o,p=chain({k:a[k] for k in k6}); print('only round 20 scores (no new facts)',f(o),yrs(o)); m=pd.read_pickle('data/all_month.pkl'); o2,_=chain({k:m[k] for k in k6}); print('   same bought monthly',f(o2))
    q=(a[a.index.year>=2015].mean()-m[m.index.year>=2015].mean())*24500; print('speed: publication less monthly, points a year, mean of 84 versions %.1f, ahead %d of 84'%(q.mean(),(q>0).sum()))
    # wayback of the notice archive: ids must rise with time
    bad=[];n=0
    for g_ in sorted(glob.glob('../monthly_sales/data/cn/*.parquet')):
        d=pd.read_parquet(g_,columns=['id','t','rev']); d=d[d.rev].sort_values('id'); n+=len(d); m_=d.t.cummax(); bad.append((m_-d.t>86400).sum())
    print('notices',n,'whose moment lies over a day before that of an older id:',sum(bad))
    # daily prices against the exchange, entry to entry
    import importlib
    b_=np.load('data/b.npz',allow_pickle=True); off=b_['sO']; ex=[]
    ev=[]
    T_='../../round20/asia_stocks/data/tw/'
    for pre in('x','ox'):
        for k in('div','cut'): ev.append(pd.read_parquet(T_+f'{pre}_{k}.parquet')[['date','code','prev','ref']].assign(k=k))
    ev.append(pd.read_parquet(T_+'x_par.parquet')[['date','code','prev','ref']].assign(k='par')); ev=pd.concat(ev).drop_duplicates(['date','code','k']); ev=ev[(ev.prev>0)&(ev.ref>0)]; ci={x:i for i,x in enumerate(codes)}
    A=np.zeros((len(ent),N)); ed=days[ent].values
    for d_,c_,pv,rf,k in zip(ev.date.values,ev.code,ev.prev,ev.ref,ev.k):
        t=np.searchsorted(ed,d_)
        if c_ in ci and 0<t<len(ent): A[t,ci[c_]]+=np.log((rf+.79*(pv-rf))/rf if k=='div' and pv>rf else pv/rf)
    P=O[ent]*AF[ent]
    for Y in range(2015,2027):
        t=[i for i in range(1,len(ent)) if str(fms[i])[:4]==str(Y)]; r1=np.log(off[t]/off[[i-1 for i in t]])+A[t]; r2=np.log(P[t]/P[[i-1 for i in t]]); l=V[[i-1 for i in t]]>=1e7; e=(r2-r1)[l]; e=e[np.isfinite(e)]; ex.append((Y,round(float((np.abs(e)>.03).mean()*100),2),round(float(e.mean()*100),3)))
    print('month growth, daily file less exchange: year, % of name-months off >3%, mean gap %',ex)
    el=[(~(np.isfinite(SF['sue'][pm[str(pd.Period(fms[t])-1)]])&np.isfinite(SF['rec'][pm[str(pd.Period(fms[t])-1)]])))[V[t]>=1e7].mean() for t in range(24,len(fms))]; print('liquid names without sales facts, by year',pd.Series(el).groupby([str(x)[:4] for x in fms[24:]]).mean().round(3).to_dict())
if part=='2':
    W=weights(panel()); sc=scores(W); i7=list(codes).index('7610'); s7={d:(np.where(np.arange(N)==i7,np.nan,v[0]),v[1]) for d,v in sc.items()}
    ch={2015:'mix/10/8',2016:'fm/10/2',2017:'fm/10/2',**{Y:'pos/20/2' for Y in range(2018,2025)},2025:'blendp/40/2',2026:'fm/10/8'}
    def ch_run(sc,**k):
        R={v:run(sc,SC.index(v.split('/')[0]),int(v.split('/')[1]),int(v.split('/')[2]),**k) for v in set(ch.values())}; return pd.concat([R[v][R[v].index.year==Y] for Y,v in ch.items()])
    x=ch_run(s7); print('mine without 7610, same choices',f(x),yrs(x)); x=run(s7,3,20,4); x=x[x.index.year>=2015]; print('fm/20/4 without 7610',f(x),yrs(x))
    for n,k in(('2x costs',dict(cx=2.)),('0.5% worse',dict(slip=.005)),('fee NT$80 minimum, 0.1425%',dict(minfee=80.,comm=.001425))): x=ch_run(sc,**k); print('mine',n,f(x),yrs(x))
    rng=np.random.default_rng(1); out=[]
    base=run(sc,3,20,4); 
    for s in range(30):
        perm={}; q={}; z=None; prev=None
        for d in sorted(sc):
            v=sc[d][0][3]
            if z is None: z=np.full(N,np.nan)
            z=z.copy(); chg=np.isfinite(v)&((prev is None) | (v!=prev) if prev is not None else np.isfinite(v)); z[~np.isfinite(v)]=np.nan; z[chg]=.7*np.nan_to_num(z[chg])+rng.normal(size=chg.sum()); prev=v; q[d]=(np.tile(z,(1,1)),sc[d][1])
        x=run(q,0,20,4); out.append(st(x[x.index.year>=2015])[:2])
    o=np.array(out); print('30 random-score books (20 names, keep 4): mean %.1f/%.2f, best %.1f/%.2f'%(o[:,0].mean(),o[:,1].mean(),o[:,0].max(),o[:,1].max()),'| real fm/20/4',f(base[base.index.year>=2015]))
