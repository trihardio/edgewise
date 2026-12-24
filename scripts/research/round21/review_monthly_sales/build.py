"""Own rebuild, part 1: raw files -> daily prices, notice moments, facts. Written before the lab's code was opened."""
import pandas as pd, numpy as np, glob, re, os, sys, pickle, warnings; warnings.filterwarnings('ignore')
R20='../../round20/'; T=R20+'asia_stocks/data/tw/'; L='../monthly_sales/data/'; RV=R20+'review_asia_stocks/data/'
# ---- official signal/entry days, names of the date
Q={b:pd.read_parquet(RV+f'px_{b}.parquet').assign(b=b) for b in('sii','otc')}
q=pd.concat(Q.values()); q=q[q.fm>='2012-01']
g=q.groupby('fm').date; q['s']=q.date==g.transform('min'); q['e']=q.date==g.transform('max')
liq=set(q[q.s&(q.val>=1e7)].code); 
fy={os.path.basename(f)[:4]:f for f in glob.glob(T+'yahoo/*')}; fy.update({f[-12:-8]:f for f in glob.glob(L+'px/*')})
ff={f[-12:-8]:f for f in glob.glob(L+'pxfm/*')}
codes=sorted(c for c in liq if c in fy or c in ff); ci={c:i for i,c in enumerate(codes)}; N=len(codes)
ev=[]
for b,pre in(('sii','x'),('otc','ox')):
    for k,f in(('div',pre+'_div'),('div','x_div0'),('cut',pre+'_cut'),('par','x_par')):
        if os.path.exists(T+f+'.parquet') and not(b=='otc' and f.startswith('x_')): ev.append(pd.read_parquet(T+f+'.parquet')[['date','code','prev','ref']].assign(k=k))
ev=pd.concat(ev).drop_duplicates(['date','code','k']); ev=ev[(ev.prev>0)&(ev.ref>0)&(ev.date>='2012-01-01')&ev.code.isin(ci)]
ser={}; src={}
for c in codes:
    # dead names: FinMind raw prices; else Yahoo
    if c in fy: d=pd.read_parquet(fy[c]); src[c]='y'
    if c in ff:
        z=pd.read_parquet(ff[c])
        if c not in fy or len(z)>len(d[d.index>=z.index[0]])+20: d=z; src[c]='f'
    d=d[d.index>='2012-01-01']; ser[c]=d[~d.index.duplicated()]
cnt=pd.concat([pd.Series(1,index=ser[c].index) for c in codes[::8]]).groupby(level=0).size()
ch=pd.concat([(ser[c].c.pct_change().fillna(0)!=0).astype(int) for c in codes[::8]]).groupby(level=0).mean()
days=pd.DatetimeIndex(sorted(set(cnt.index[(cnt>30)&(ch.reindex(cnt.index)>.2)])|set(q.date))); days=days[days<='2026-12-23']; D=len(days)
O=np.full((D,N),np.nan,'f4'); C=O.copy(); AF=np.ones((D,N),'f8')   # AF: net total-return factor
for c,j in ci.items():
    d=ser[c]; d=d[d.index.isin(days)&(d.c>0)]; ix=days.get_indexer(d.index)
    O[ix,j]=np.where(d.o>0,d.o,np.nan); C[ix,j]=d.c
    if src[c]=='y':
        r=(d.a/d.c).values; gf=np.r_[1,r[1:]/r[:-1]]; gf=np.where(gf>1.0005,1+.79*(gf-1),1.); AF[ix,j]=np.cumprod(gf)
        x=pd.Series(AF[ix,j],index=ix).reindex(range(D)).ffill().fillna(1); AF[:,j]=x.values
    else:
        s=np.ones(D)
        for r_ in ev[ev.code==c].itertuples():
            f=(r_.ref+.79*(r_.prev-r_.ref))/r_.ref if(r_.k=='div' and r_.prev>r_.ref) else r_.prev/r_.ref
            t=days.searchsorted(r_.date); 
            if t<D: s[t]*=f
        AF[:,j]=np.cumprod(s)
# ---- official monthly fields on signal and entry day
fms=sorted(q.fm.unique()); sig=days.get_indexer(pd.DatetimeIndex(q[q.s].groupby('fm').date.first().reindex(fms))); ent=days.get_indexer(pd.DatetimeIndex(q[q.e].groupby('fm').date.first().reindex(fms)))
def piv(m,col): 
    z=q[q[m]&q.code.isin(ci)].sort_values('vol').drop_duplicates(['fm','code'],keep='last'); return z.pivot(index='fm',columns='code',values=col).reindex(index=fms,columns=codes).values.astype(float)
S={'C':piv('s','close'),'V':piv('s','val'),'O':piv('e','open'),'Ce':piv('e','close')}
pe=pd.read_parquet(L+'pe_otc.parquet'); pe=pe[pe.code.isin(ci)]; pe['fm']=pe.date.dt.strftime('%Y-%m'); print('pe_otc days match signal day',pe.date.isin(days[sig]).mean())
PE=piv('s','pe'); po=pe.drop_duplicates(['fm','code']).pivot(index='fm',columns='code',values='pe').reindex(index=fms,columns=codes).values.astype(float); listed=np.isfinite(S['C'])
PE=np.where(np.isfinite(PE),PE,po); EP=np.where(PE>0,1/PE,0.); EP[~listed]=np.nan
# raw price per Yahoo unit
RS=np.full((D,N),np.nan,'f4')
for t in range(len(fms)): RS[sig[t]+1]=S['C'][t]/C[sig[t]]
RS=pd.DataFrame(RS).ffill().fillna(1).values.astype('f4')
# ---- check daily prices against the exchange: entry-to-entry growth, and the open itself
o1=S['O'][:]*1.; yo=O[ent]*RS[ent]; rel=np.where(S['V']>=1e7,yo/o1-1,np.nan); yr=np.array([f[:4] for f in fms])
print('open on entry day vs exchange, share off by >1% / >5%'); print({y:(round(float(np.nanmean(np.abs(rel[yr==y])>.01)*1),3),round(float(np.nanmean(np.where(np.isfinite(rel[yr==y]),np.abs(rel[yr==y])>.05,np.nan))),3)) for y in sorted(set(yr))})
# ---- sales
R=pd.concat([pd.read_parquet(RV+f'rev_{b}.parquet') for b in('sii','otc')]).drop_duplicates(['period','code'])[['period','code','rev','rev_py']]
fs=pd.read_parquet(RV+'fm_sales.parquet'); fs['period']=fs.revenue_year.astype(int).astype(str)+'-'+fs.revenue_month.astype(int).astype(str).str.zfill(2); fs['rev']=fs.revenue/1000
py=fs.set_index(['period','code']).rev; fs['rev_py']=[py.get((f'{int(p[:4])-1}{p[4:]}',c),np.nan) if True else 0 for p,c in zip(fs.period,fs.code)]
fs['rev_py']=[x if np.isscalar(x) else np.nan for x in fs.rev_py]
R=pd.concat([R,fs[['period','code','rev','rev_py']]]).drop_duplicates(['period','code'])
per=[str(p) for p in pd.period_range('2006-01','2026-11',freq='M')]
rev=R[R.code.isin(ci)].pivot(index='period',columns='code',values='rev').reindex(index=per,columns=codes).values.astype(float); rpy=R[R.code.isin(ci)].pivot(index='period',columns='code',values='rev_py').reindex(index=per,columns=codes).values.astype(float)
# ---- notices: moment in Taipei, matched by code or by printed sales and growth
A=[]; pat=re.compile(r'^(.*?)(\d{1,2})月(?:份)?營收(-?[\d.,]+)億元年(增|減)([\d.,]+)%')
stat={}
pi={p:i for i,p in enumerate(per)}
STM=np.full((len(per),N),np.nan)
for f in sorted(glob.glob(L+'cn/*.parquet')):
    pub=f[-15:-8]; p=str(pd.Period(pub)-1); m=pi.get(p)
    if m is None: continue
    d=pd.read_parquet(f); d=d[d.rev].sort_values('t'); y=(rev[m]/rpy[m]-1)*100; rv=rev[m]/1e5; k=[0,0,0]
    for t,c,ti in zip(d.t,d.code.astype(str),d.title):
        z=pat.match(ti.replace(' ',''))
        if not z or int(z[2])!=int(p[5:]): k[2]+=1; continue
        a=float(z[3].replace(',','')); b=float(z[5].replace(',',''))*(1 if z[4]=='增' else -1)
        ok=(np.abs(rv-a)<=.0101)&(np.abs(y-b)<=.0151)
        if c[:4] in ci and len(c)==4: j=ci[c]; k[1]+=not ok[j]
        elif len(c)==4 or len(c)==6: continue
        else:
            w=np.flatnonzero(ok); 
            if len(w)!=1: k[2]+=1; continue
            j=w[0]
        if not np.isfinite(STM[m,j]): STM[m,j]=t; k[0]+=1
    stat[pub]=k
s=pd.DataFrame(stat,index=['matched','num_differs','unmatched']).T; print(s.groupby(s.index.str[:4]).sum().T.to_string())
# trading day whose open can use it: stamp before 08:30 Taipei
tp=pd.to_datetime(STM.ravel(),unit='s')+pd.Timedelta(hours=8)
x=days.searchsorted((tp-pd.Timedelta(hours=8,minutes=30)).normalize()+pd.Timedelta(days=0),side='left'); late=(tp-tp.normalize())>=pd.Timedelta(hours=8,minutes=30)
x=np.where(late,days.searchsorted(tp.normalize(),side='right'),days.searchsorted(tp.normalize(),side='left')).astype(float); x[~np.isfinite(STM.ravel())]=np.nan
PD=x.reshape(STM.shape)
np.savez('data/b.npz',days=days.values,O=O,C=C,AF=AF.astype('f4'),RS=RS,sig=sig,ent=ent,fms=np.array(fms),codes=np.array(codes),EP=EP,rev=rev,rpy=rpy,PD=PD,per=np.array(per),STM=STM,isf=np.array([src[c]=='f' for c in codes]),**{'s'+k:v for k,v in S.items()})
print(D,N,'fm names',sum(v=='f' for v in src.values()),days[0],days[-1], pd.Series(days.year).value_counts().sort_index().to_dict())
