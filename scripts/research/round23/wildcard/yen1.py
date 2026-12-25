"""Pay Day Yen, last tests: yearly pick with short holds only, vol filter on top, one minute late, cost break-even, leverage, bad days, versions of the picking rule."""
from fxlib import *; from jpcal import *
import fx6, fx9
from fx6 import P,K,go,J,yr,stat,yearly,UP_IN,X,DN_OUT
pay=go.values>0
def allv(mult=1.,late=0,add=0.,filt=0):
    o={}; cols=list(P.columns)
    for side,A,B in (('up',UP_IN,X),('dn',X,DN_OUT)):
        for a in A:
            for b in B:
                s=1 if side=='up' else -1; r=s*(np.exp(P[b].values-P[a].values)-1)*1e4; c=fx6.legcost(side,a,b)
                pos=pay&np.isfinite(r)
                if filt:
                    z=r/(fx9.vol*1e4); q=np.zeros(len(J),bool)
                    for y in range(2003,2027): q|=(yr==y)&(z[pay&(yr<y)&np.isfinite(z)].mean()*fx9.vol*1e4>filt*c)
                    pos=pos&q
                o[(side,a,b)]=np.where(pos,np.nan_to_num(r)-c*mult-2*add,0.)/1e4
    return pd.DataFrame(o,index=J)
def pick(V,VV,y0=2009,look=8,share=10,outs=None,sides=('up','dn')):
    o=[]; R={}
    for y in range(y0,2027):
        z=pd.Series(0.,J[yr==y])
        for side in sides:
            past=V[side].loc[f'{y-look}':f'{y-1}']; s=past.mean()/past.std()
            if side=='dn' and outs: s=s[[c for c in s.index if c[1]<=outs]]
            s=s.sort_values(); k=[p for p in s.index[-max(1,len(s)//share):] if past[p].mean()>0]; R[y,side]=k
            if k: z=z+VV[side].loc[f'{y}'][k].mean(axis=1)
        o.append(z)
    return pd.concat(o),R
if __name__=='__main__':
    V=allv(); V2=allv(2.)
    for lab,kw in (('pick, all exits',{}),('exits to 10:30',dict(outs='10:30')),('exits to 11:00',dict(outs='11:00')),('top fifth, to 10:30',dict(share=5,outs='10:30')),('one best, to 10:30',dict(share=1000,outs='10:30')),('5 years back, to 10:30',dict(look=5,outs='10:30')),('all years back, to 10:30',dict(look=30,outs='10:30')),('only before the fix',dict(sides=('up',))),('only after, to 10:30',dict(sides=('dn',),outs='10:30'))):
        y,R=pick(V,V,**kw); y2,_=pick(V,V2,**kw); print(stat(y,lab),'| 2x cost',stat(y2)[35:59]); 
    for f in (1,2): F=allv(filt=f); F2=allv(2.,filt=f); print(stat(pick(F,F,outs='10:30')[0],f'filter {f}, to 10:30'),'| 2x',stat(pick(F,F2,outs='10:30')[0])[35:59])
    y,R=pick(V,V,outs='10:30'); print(yearly(y)); y2,_=pick(V,V2,outs='10:30'); print('2x',yearly(y2)); print('rules 2026',R[2026,'up'],R[2026,'dn'])
    for a in (-.2,-.1,.1,.2,.3,.4): print('cost %+.1f bp a side'%a,stat(pick(V,allv(1.,add=a),outs='10:30')[0])[35:59])
    w=y[y!=0].sort_values(); print('worst',[(str(d)[:10],round(100*v,2)) for d,v in w.head(6).items()],'best',[(str(d)[:10],round(100*v,2)) for d,v in w.tail(4).items()])
    e=lambda s:(1+s).cumprod(); 
    for L in (1,3,5,8,12):
        z=y*L; q=e(z); n=(z.index[-1]-z.index[0]).days/365.25; rng=np.random.default_rng(0); b=np.array([rng.choice(z[z!=0].values,71*3) for _ in range(4000)]); half=((1+b).cumprod(1).min(1)<.5).mean(); print(f'{L}x: {100*(q.iloc[-1]**(1/n)-1):.1f}% a year, vol {100*z.std()*245**.5:.1f}%, worst fall {100*(1-q/q.cummax()).max():.1f}%, chance of losing half in 3 years {100*half:.1f}%')
    wk=y.resample('W').sum(); mo=y.resample('ME').sum(); print('green days %.0f%% of traded, weeks %.0f%%, months %.0f%%'%(100*(y[y!=0]>0).mean(),100*(wk[wk!=0]>0).mean(),100*(mo>0).mean()),'without best year',stat(y[y.index.year!=2017])[35:59]); r=y[y!=0]*1e4; print('avg %.2f bp, trades %d, t %.1f, 2017-26 t %.1f'%(r.mean(),len(r),r.mean()/r.std()*len(r)**.5,(lambda q:q.mean()/q.std()*len(q)**.5)(r['2017':])))
    y.rename('ret').rename_axis('date').to_csv(H/'data/ret_pay_day_yen.csv')
