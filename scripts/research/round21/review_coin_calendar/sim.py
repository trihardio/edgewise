# 72 settings, hourly marking, fixed units, yearly choice of the best five on earlier days
import pandas as pd,numpy as np,itertools,sys
R='scripts/research/round21/review_coin_calendar/';P=R+'data/'
syms=open(P+'syms.txt',encoding='utf8').read().split('\n');ix=pd.date_range('2020-01-01','2026-11-30 23:00',freq='h',tz='UTC');n=len(ix)
O,H,Q,F=[np.load(P+k+'.npy',mmap_mode='r') for k in 'ohqf']
import os
meme=set(pd.read_csv('scripts/research/round20/statarb/data/coins.csv').query("cls=='meme'").symbol)
I={s:i for i,s in enumerate(syms)};BT,ET=I['BTCUSDT'],I['ETHUSDT']
FF={}
def px(i):
    if i not in FF: FF[i]=pd.Series(np.asarray(O[i],dtype='float64')).ffill().values
    return FF[i]
notalt={I[s] for s in ['BTCUSDT','ETHUSDT'] if s in I}|{i for i,s in enumerate(syms) if s[:-4] in('USDC','BUSD','PAXG','XAU','XAG','TSLA','BTCDOM','DEFI','USTC','TUSD','FDUSD','BTCST')}
def prep(e,delay=1):
    out=[]
    for r in e.itertuples():
        h=r.h+delay-1; i=r.i
        if h>=n-1 or not Q[i,h]>0: continue
        p=px(i); ok=True
        if h>=24 and np.isfinite(p[h-24]) and p[h-24]>0:
            a=np.asarray(O[:,h])/np.asarray(O[:,h-24])-1; x=p[h]/p[h-24]-1-np.nanmean(a)
        else: x=0.
        lo=max(0,h-720); d=p[lo:h+1][::-24][::-1]; d=np.diff(np.log(d[np.isfinite(d)])); vol=d.std(ddof=1) if len(d)>=10 else np.nan
        qv=np.nansum(np.asarray(Q[:,max(0,h-168):h]),1); qv[list(notalt)]=0; alts=[j for j in np.argsort(-qv) if j!=i and Q[j,h]>0][:15]
        out.append(dict(h=h,i=i,sym=syms[i],age=r.age,x=x,vol=vol,alts=alts,t=r.t,title=r.title,kind=r.kind,src=r.src))
    return out
def leg(i,h,e,side):  # cumulative pnl per $ of entry notional at each hour open h..e, price + funding
    p=px(i)[h:e+1]; f=np.asarray(F[i,h:e+1],dtype='float64').copy(); f[0]=0
    r=p/p[0]; return side*(r-1)-side*np.cumsum(f*r), r[-1]
def sim(ev,filt,hold,hedge,size,cm=1.,stop=None,lev=1.,young=0.):
    pnl=[];eq=1.;H_=np.zeros(n);open_=[];tr=[]
    # equity path hour by hour is needed only at entries: keep list of (h,e,notional,curve)
    def equity(t):
        s=1.
        for a in done: s+=a[2]*a[3][min(t-a[0],len(a[3])-1)] if t>=a[0] else 0
        return s
    done=[]
    for v in ev:
        if filt=='30' and v['age']<30 or filt=='60' and v['age']<60 or filt=='nd' and v['x']<-.10: continue
        h=v['h'];e=min(h+hold,n-1); E=equity(h)
        w=.25 if size=='eq' else min(.30,.25*.06/v['vol'] if v['vol']>0 else .25)
        used=sum(a[2]/E for a in done if a[1]>h)/lev; w=min(w,max(0,1-used))
        if w<.01: continue
        c,re=leg(v['i'],h,e,-1); side=(.0005+(.01 if v['sym'] in meme else .001))*cm+(young if v['age']<60 else 0); c=c-side; x=c.copy(); x[-1]-=side*re
        if hedge!='none':
            js=[BT,ET] if hedge=='be' else v['alts']; hc=.0007*cm if hedge=='be' else .0012*cm
            for j in js: a,b=leg(j,h,e,1); a=a-hc; a[-1]-=hc*b; x+=a/len(js)
        if stop:
            k=np.where(np.asarray(H[v['i'],h:e])/px(v['i'])[h]-1>=stop)[0]
            if len(k): k=k[0]+1; x=np.r_[x[:k+1]]; x[-1]-=side*re+(0 if hedge=='none' else hc); e=h+k
        done.append((h,e,w*E*lev,x)); tr.append(dict(t=ix[h],sym=v['sym'],net=x[-1],w=w,age=v['age'],kind=v['kind'],src=v['src'],title=v['title']))
    S=np.zeros(n)
    for a in done: S[a[0]:a[1]+1]+=a[2]*a[3]; S[a[1]+1:]+=a[2]*a[3][-1]
    d=np.r_[S[23::24]]+1; d=np.r_[1,d]; ret=pd.Series(d[1:]/d[:-1]-1,index=ix[::24].tz_localize(None))
    return ret,pd.DataFrame(tr)
def stats(r):
    eq=(1+r).cumprod(); y=len(r)/365.25; sd=r.std()
    return dict(cagr=round(100*(eq.iloc[-1]**(1/y)-1),1),sh=round(r.mean()/sd*365**.5,2) if sd else 0,dd=round(100*(1-eq/np.maximum(eq.cummax(),1)).max(),1))
yrs=lambda r:{int(y):round(100*((1+g).prod()-1),1) for y,g in r.groupby(r.index.year)}
G=list(itertools.product(['any','30','60','nd'],[72,168,336],['be','alt','none'],['eq','vol']))
def grid(ev,**k): return pd.DataFrame({g:sim(ev,*g,**k)[0] for g in G})
def roll(M,years=range(2022,2027),pick=None,top=5):
    out=[];ch={}
    for y in years:
        p=M[(M.index>='2020-03-01')&(M.index.year<y)]; s=p.mean()/p.std().replace(0,np.nan); c=pick[y] if pick else list(s.sort_values(ascending=False,kind='stable').index[:top]); ch[y]=c
        out.append(M.loc[M.index.year==y,c].mean(axis=1))
    return pd.concat(out),ch
if __name__=='__main__':
    e=pd.read_csv(R+(sys.argv[1] if len(sys.argv)>1 else 'my_events.csv'),parse_dates=['t']); ev=prep(e); tag=sys.argv[2] if len(sys.argv)>2 else 'mine'
    M=grid(ev); M.columns=['|'.join(map(str,c)) for c in M.columns]; M.to_parquet(P+f'grid_{tag}.parquet'); r,ch=roll(M)
    print(tag,len(ev),stats(r),yrs(r),'ex2025',stats(r[r.index.year!=2025])); print(ch[2026]); r.rename('ret').rename_axis('date').to_csv(R+f'returns_{tag}.csv')
    a,t=sim(ev,'any',168,'be','eq'); x=t.net; print('168 any be eq: n',len(x),'mean',round(100*x.mean(),2),'t',round(x.mean()/x.std()*len(x)**.5,2),'win',round((x>0).mean(),2),t.groupby(t.t.dt.year).net.agg(['count','mean']).round(3).T.to_dict('list')); t.to_csv(R+f'trades168_{tag}.csv',index=False)
    a,t=sim(ev,'any',336,'be','eq'); x=t.net; print('336: mean',round(100*x.mean(),2),'t',round(x.mean()/x.std()*len(x)**.5,2))
