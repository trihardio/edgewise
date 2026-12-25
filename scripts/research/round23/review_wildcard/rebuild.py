"""Fix Clock rebuilt from the claim's words (written before opening the lab's code). Prices: fraction returns at 1x, spreads in fraction of price."""
import pandas as pd, numpy as np, sys, warnings; warnings.filterwarnings('ignore')
R='scripts/research/round23/review_wildcard/data/'
rd=lambda n: pd.read_parquet(R+n+'.parquet')
n225=pd.read_csv(R+'n225.csv',index_col=0,parse_dates=True).iloc[:,0].dropna(); spx=pd.read_csv(R+'gspc.csv',index_col=0,parse_dates=True).iloc[:,0].dropna()
days=pd.bdate_range('2001-01-01','2026-12-24'); yr=days.year.values
bank=pd.Series(days.isin(n225.index),index=days); bank[pd.to_datetime(['2020-10-01','2009-09-01','2010-07-20','2010-09-15','2026-12-24'])]=True; bank[pd.Timestamp('2018-07-16')]=False   # exchange breakdown, three days missing at Yahoo, one bogus row on Marine Day
def paydays():
    b=days[bank.values]; out={}
    for m in pd.period_range('2001-01','2026-12',freq='M'):
        for d in (5,10,15,20,25,0):
            t=pd.Timestamp(m.year,m.month,d) if d else m.end_time.normalize()
            if t>days[-1]: continue
            k=b[b<=t]
            if len(k) and k[-1] not in out or d==0: out[k[-1]]=d
    return pd.Series(out)
PD=paydays(); tag=PD.reindex(days)
SETS={'all':[5,10,15,20,25,0],'10-25':[10,15,20,25],'no5':[10,15,20,25,0]}
COMM=0.6e-4  # 0.2 commission + 0.1 slippage a side
def spread_tab(px,sp,mask,cap=None):
    """fraction-of-price spread by year and minute, mean over the days of `mask`; 2009-14 = 1.5x and before 2009 = 3x of 2015-16"""
    f=(sp/px)[np.asarray(mask)].reindex(days); t=f.groupby(yr).mean()
    b=t.loc[2015:2016].mean()
    for y in range(2001,2027):
        if y<2009: t.loc[y]=3*b
        elif y<2015: t.loc[y]=1.5*b
    t=t.fillna(b); return pd.DataFrame(t.loc[yr].values,index=days,columns=sp.columns)
def top(X,k,first,last,look=8,minyears=0):
    """X: days x versions net returns. Each January take the k best by Sharpe over earlier years with mean above zero; weights 1/len(kept)."""
    w=np.zeros(X.shape); V=X.fillna(0).values; pick={}
    for y in range(first,last+1):
        m=(yr<y)&(yr>=(y-look if look else 0)); v=V[m]; mu=v.mean(0); sh=mu/(v.std(0)+1e-12)
        o=[i for i in np.argsort(-sh)[:k] if mu[i]>0]; pick[y]=o
        if o: w[np.ix_(yr==y,o)]=1/len(o)
    return pd.Series((V*w).sum(1),index=days),pick
def legs(p,sp_pay,sp_hol,mult=1.0,shift=0,ent_exit=('10:05','10:10','10:15','10:20','10:30'),turn=('09:52','09:53','09:54','09:55','09:56','09:57'),mode='bid'):
    L,S,H={}, {}, {}
    ent=('08:00','08:30','09:00','09:15','09:30')
    late={t:f'09:{int(t[3:])+shift:02d}' for t in turn}
    for sn,ds in SETS.items():
        on=tag.isin(ds).values
        for e in ent:
            for x in turn:
                c=sp_pay[e] if mode=='bid' else (sp_pay[e]+sp_pay[late[x]])/2
                L[(sn,e,x)]=(p[late[x]]/p[e]-1-mult*(c+COMM)).where(on)
        for e in turn:
            for x in ent_exit:
                c=sp_pay[x] if mode=='bid' else (sp_pay[x]+sp_pay[late[e]])/2
                S[(sn,e,x)]=(-(p[x]/p[late[e]]-1)-mult*(c+COMM)).where(on)
    hol=~bank.values
    for e in ('08:30','09:00','09:30'):
        for x in ('09:55','10:30','11:00','12:00','15:00'):
            c=sp_hol[x] if mode=='bid' else (sp_hol[x]+sp_hol[e])/2
            H[(e,x)]=(-(p[x]/p[e]-1)-mult*(c+COMM)).where(hol)
    return pd.DataFrame(L),pd.DataFrame(S),pd.DataFrame(H)
# month end
b_uk=days
per=days.to_period('M'); rank=pd.Series(1,index=days).groupby(per).transform(lambda s: np.arange(len(s),0,-1))
def mtd():
    s=spx.reindex(spx.index); pm=s.groupby(s.index.to_period('M')).last().shift(1); m=pd.Series(s.values/pm.reindex(s.index.to_period('M')).values-1,index=s.index)
    out=[]
    for d in days:
        k=s.index.searchsorted(d)-1; out.append(m.iloc[k] if k>=0 and s.index[k].to_period('M')==d.to_period('M') else np.nan)
    return pd.Series(out,index=days)
PAIRS={'EURUSD':1,'GBPUSD':1,'AUDUSD':1,'USDJPY':-1}
def monthend(P,SP,m,mult=1.0,mode='bid',last=2,fix='15:59'):
    on=(rank<=last).values&m.notna().values; A,B={},{}
    size={'sign':np.sign(m),'prop':(m/0.04).clip(-1,1),'big':np.sign(m).where(m.abs()>0.02,0)}
    def basket(e,x,dirn):   # dirn: +1 = short the dollar, per day series
        tot=0
        for q,sg in PAIRS.items():
            pos=dirn*sg; g=pos*(P[q][x]/P[q][e]-1)
            c=np.where(pos>0,SP[q][e],SP[q][x]) if mode=='bid' else (SP[q][e]+SP[q][x])/2
            tot=tot+(g-pos.abs()*mult*(c+COMM))/4
        return tot
    for sn,z in size.items():
        for e in ('10:00','12:00','13:15','14:00','15:00'): A[(sn,e)]=basket(e,fix,z).where(on)
        for x in ('16:30','17:00','18:00'): B[(sn,x)]=basket(fix,x,-z).where(on)
    return pd.DataFrame(A),pd.DataFrame(B)
def stats(r,name='',f='2009-01-01',l='2026-12-11',pr=True):
    r=r[f:l]; n=len(r)/ (260.9); eq=(1+r).cumprod(); c=(eq.iloc[-1]**(1/n)-1)*100; s=r.mean()/r.std()*260.9**.5; dd=(1-eq/eq.cummax().clip(lower=1)).max()*100
    if pr: print(f'{name:34s} CAGR {c:6.2f} Sharpe {s:5.2f} DD {dd:5.2f} days {int((r!=0).sum())}',flush=True)
    return c,s,dd
def years(r): return ' '.join(f'{y%100:02d}:{((1+g).prod()-1)*100:.1f}' for y,g in r['2009':].groupby(r['2009':].index.year))
def book(mult=1.0,shift=0,mode='bid',src='',**kw):
    p=rd('tk_USDJPY'); sp=rd('stk_USDJPY'); dp=rd('dtk_USDJPY'); hol=~bank.values
    if src=='duka': p=dp
    sp_pay=spread_tab(dp,sp,tag.notna()); sp_h=spread_tab(dp,sp,hol if kw.pop('holspread',True) else tag.notna())
    L,S,H=legs(p,sp_pay,sp_h,mult,shift,mode=mode,**kw)
    P={q:rd('ln_'+q) for q in PAIRS}; SP={q:spread_tab(rd('dln_'+q),rd('sln_'+q),rank<=2) for q in PAIRS}
    A,B=monthend(P,SP,mtd(),mult,mode)
    r={}; pk={}
    for n,X,k,lk in (('long',L,9,8),('short',S,9,8),('hol',H,3,8),('mePre',A,5,None),('mePost',B,3,None)): r[n],pk[n]=top(X,k,2009,2026,lk)
    return pd.DataFrame(r),pk,dict(L=L,S=S,H=H,A=A,B=B)
if __name__=='__main__':
    print('pay days a year',round(tag.notna()[days.year>=2009].sum()/18,1),'holidays a year',round((~bank)[days.year>=2009].sum()/18,1))
    for mult in (1,1.5,2):
        r,pk,V=book(mult); t=r.sum(1); stats(t,f'costs {mult}x all'); print(years(t))
        if mult==1:
            t.rename('ret').to_csv(R+'r_all.csv'); r.to_csv(R+'r_legs.csv')
            for n in r: stats(r[n],n)
            stats(r.long+r.short,'pay'); stats(r.mePre+r.mePost,'month end'); stats(t,'since 2017','2017-01-01')
            for n,K in zip(('long','short','hol','mePre','mePost'),'LSHAB'): print(n,[list(V[K].columns)[i] for i in pk[n][2026]][:9])
            for nm,q in (('since2017 ','2017'),):
                pass
