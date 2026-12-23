"""real sales of the names MOPS leaves out (FinMind) put back into the ranking"""
from core import *; from gap import labfacts, scores2, halts; import json, glob, os, warnings; warnings.simplefilter('ignore')
def fm():
    d=pd.read_parquet('data/fm_sales.parquet'); x=pd.DataFrame(dict(code=d.code,period=d.revenue_year.astype(str)+'-'+d.revenue_month.astype(str).str.zfill(2),rev=d.revenue/1000.))
    x=x.drop_duplicates(['code','period'],keep='last'); x=x[x.rev>0]; p=x.assign(period=(pd.PeriodIndex(x.period,freq='M')+12).astype(str)).rename(columns={'rev':'rev_py'}); return x.merge(p,on=['code','period'],how='left')
if __name__=='__main__':
    F=fm(); M=pd.concat([pd.read_parquet(f'data/rev_{b}.parquet') for b in('sii','otc')]).drop_duplicates(['period','code']); j=F.merge(M,on=['code','period'],suffixes=('','_m')); al=j[j.code.isin(['1101','2330','3008'])]
    q=(al.rev/al.rev_m-1).abs(); print('FinMind against MOPS, 3 living names: rows',len(al),'differ over 0.1%',(q>1e-3).mean().round(3),'by year',(q>1e-3).groupby(al.period.str[:4]).mean().round(2).to_dict())
    dd=j[~j.code.isin(['1101','2330','3008'])]; q=(dd.rev/dd.rev_m-1).abs(); print('left-out names in months MOPS still has: rows',len(dd),'differ',(q>1e-3).mean().round(3))
    n=pd.read_csv('data/need.csv',dtype={'code':str}); miss=n[n['last']<'2026-12']; print('dead names needed',len(miss),'with FinMind sales',miss.code.isin(F.code).sum())
    x13=F.copy(); x13.loc[x13.period.str[:4]=='2013','rev_py']=np.nan
    for b,y0,c0 in(('sii',2004,2007),('otc',2012,2015)):
        for tag,ex in(('survivors only',None),('dead with real sales',F),('  2013 growth blanked',x13)):
            A=panel(b,extra_rev=ex); G=facts(A); U,S=scores(A,G); Rr=returns(A); alive=np.isfinite(np.where(A['C'][-1]>0,1,np.nan)); yy=np.array([int(f[:4]) for f in A['fms']])
            rets={v:book(A,S[v[0]],Rr,v[1],v[2])[0] for v in VERS}; c,ch=chain(rets,A,y0,c0); s=stat(c); full=(A['V']>=1e7)
            print(f"{b} {tag:24s} {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}",years(c,A),'| share of liquid names scored 2014-20: %.3f'%(U.sum(1)[(yy>=2014)&(yy<=2020)].sum()/full.sum(1)[(yy>=2014)&(yy<=2020)].sum()),'20/4 %.1f'%stat(rets[('mix',20,4)][yy>=c0])['cagr'],flush=True)
            if ex is not None and tag[0]=='d':
                H=book(A,S['mix'],Rr,20,4,detail=True)[2]; g=np.array([(gg,alive[i]) for t,ii,w,gs in H if yy[t]>=2013 for i,gg in zip(ii,gs)]); print('   20/4 since 2013: position months in names now gone',int((g[:,1]==0).sum()),'mean %.2f%%'%(100*g[g[:,1]==0,0].mean()),'others',int((g[:,1]==1).sum()),'mean %.2f%%'%(100*g[g[:,1]==1,0].mean()))
                pd.to_pickle((A['ent'],rets,ch),f'data/dead_{b}.pkl')
                G2=labfacts(A,G,True,True,True); 
                for tg,RR in(("lab's conventions, dead with real sales",halts(A,Rr)),):
                    U2,S2=scores2(A,G2); c2,_=chain({v:book(A,S2[v[0]],RR,v[1],v[2],fill_next=True)[0] for v in VERS},A,y0,c0); s=stat(c2); print(f"{b} {tg} {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}",years(c2,A),flush=True)
