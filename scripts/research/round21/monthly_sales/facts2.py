"""New sales facts beside round 20's six, monthly rule (entry on the session after the 11th). Season surprise, Lunar New Year pairs, two-year stacks, P/E of the second board. Rank correlation with the next month, alone and after the old mix."""
import os,sys,pathlib,numpy as np,pandas as pd,pickle
H=pathlib.Path(__file__).resolve().parent; REV=H.parents[1]/'round20/review_asia_stocks'; os.chdir(REV); sys.path.insert(0,str(REV)); sys.argv=['x']
import core; from dead import fm; import warnings; warnings.simplefilter('ignore')
def new(A,G):
    rev,py=A['rev'],A['py']; M,N=rev.shape; mon=np.array([int(p[5:]) for p in A['per']]); L=np.log(np.where(rev>0,rev,np.nan)); F={}
    # the year-ago column fills the first year
    yoy=np.where((py>0)&(rev>0),np.log(np.where(rev>0,rev,1)/np.where(py>0,py,1)),np.nan); F['yoyl']=yoy
    d=np.full((M,N),np.nan); d[1:]=L[1:]-L[:-1]; sea=np.full((M,N),np.nan); ssd=sea.copy(); trend=sea.copy(); st2=sea.copy(); lny=sea.copy(); y3=sea.copy(); y12=sea.copy(); cons=sea.copy(); fc=sea.copy(); bigm=sea.copy()
    for m in range(M):
        if m>=37:
            h=np.stack([d[m-12],d[m-24],d[m-36]]); sea[m]=d[m]-h.mean(0); ssd[m]=sea[m]/(np.nanstd(d[m-36:m],0)+.05)
        if m>=24: st2[m]=yoy[m]+yoy[m-12]
        if m>=4: fc[m]=yoy[m]-np.nanmedian(yoy[m-3:m],0)
        if m>=14: y3[m]=np.log(rev[m-2:m+1].sum(0)/py[m-2:m+1].sum(0)); 
        if m>=24: y12[m]=np.log(rev[m-11:m+1].sum(0)/py[m-11:m+1].sum(0)); fc12=y12[m]; F.setdefault('gapfast',np.full((M,N),np.nan))[m]=y3[m]-fc12
        if m>=6: cons[m]=(yoy[m-5:m+1]>0).sum(0)+(np.diff(yoy[m-6:m+1],axis=0)>0).sum(0)*.5
        if m>=15:   # Jan and Feb read as a pair; other months alone; scaled by the past year of the same
            if mon[m]==2: v=np.log(rev[m-1:m+1].sum(0)/py[m-1:m+1].sum(0))
            elif mon[m]==1: v=np.log((rev[m-1:m+1]).sum(0)/py[m-1:m+1].sum(0))
            else: v=yoy[m]
            h=yoy[m-12:m]; lny[m]=(v-np.nanmedian(h,0))/(np.nanmean(np.abs(h-np.nanmedian(h,0)),0)*1.25+.03)
        if m>=60: bigm[m]=rev[m]/np.nanmax(rev[m-60:m],0)
    F.update(sea=sea,ssd=ssd,st2=st2,fc=fc,y3=y3,y12=y12,cons=cons,lny=lny,rec60=bigm)
    per={p:i for i,p in enumerate(A['per'])}; idx=np.array([per.get(str(pd.Period(f)-1),-1) for f in A['fms']]); K={k:np.where((idx>=0)[:,None],v[idx],np.nan) for k,v in F.items()}
    # price reaction already spent: one-month price change; sales per market value is not on file
    Lp=np.log(np.where(A['C']>0,A['C'],np.nan))+A['adjs']; m1=np.full(Lp.shape,np.nan); m1[1:]=Lp[1:]-Lp[:-1]; K['rev1']=-m1; m12=np.full(Lp.shape,np.nan); m12[12:]=Lp[12:]-Lp[:-12]; K['mom12']=m12
    lv=np.log(np.where(A['V']>0,A['V'],np.nan)); K['quiet']=-lv; 
    for k in K: K[k]=np.where(np.isfinite(K[k]),K[k],np.nan)
    return K
def get(b):
    A=core.panel(b,extra_rev=fm()); 
    if b=='otc':
        z=pd.read_parquet(H/'data/pe_otc.parquet'); z['fm']=z.date.dt.strftime('%Y-%m'); A['pe']=z.pivot_table(index='fm',columns='code',values='pe',aggfunc='first').reindex(index=A['fms'],columns=A['codes']).values.astype(float)
        zz=z.assign(k=1).pivot_table(index='fm',columns='code',values='k',aggfunc='first').reindex(index=A['fms'],columns=A['codes']).values; A['pe']=np.where(np.isfinite(A['pe']),A['pe'],np.where(zz==1,0.,np.nan)); A['pb']=z.pivot_table(index='fm',columns='code',values='pb',aggfunc='first').reindex(index=A['fms'],columns=A['codes']).values.astype(float)
    G=core.facts(A); 
    if b=='otc': G['ep']=np.where(np.isfinite(A['pe']),G['ep'],np.nan)
    return A,G,new(A,G),core.returns(A)
if __name__=='__main__':
    for b in('sii','otc'):
        A,G,K,R=get(b); U,S=core.scores(A,G); r=R[0]; pickle.dump((A,G,K,R,U,S),open(H/f'data/m_{b}.pkl','wb')); y=np.array([int(f[:4]) for f in A['fms']]); X={**{k:v for k,v in G.items() if v is not None},**K,'MIX':S['mix'],'FOUR':S['four']}; mx=core.rank(S['mix'],U); rr=core.rank(r,U&np.isfinite(r)); out=[]
        for k,v in X.items():
            q=core.rank(v,U&np.isfinite(r)); ic=[];pic=[];top=[]
            for t in range(len(y)-1):
                j=np.isfinite(q[t])&np.isfinite(rr[t])&np.isfinite(mx[t])
                if j.sum()<100: ic.append(np.nan);pic.append(np.nan);top.append(np.nan);continue
                ic.append(np.corrcoef(q[t][j],rr[t][j])[0,1]); B=np.c_[np.ones(j.sum()),mx[t][j]]; res=q[t][j]-B@np.linalg.lstsq(B,q[t][j],rcond=None)[0]; pic.append(np.corrcoef(res,rr[t][j])[0,1]); top.append(r[t][j][q[t][j]>.9].mean()-r[t][j].mean())
            ic,pic,top=[np.array(a+[np.nan]) for a in(ic,pic,top)]; T=lambda a,m:np.nanmean(a[m])/np.nanstd(a[m])*np.isfinite(a[m]).sum()**.5; e=(y<2015); l=~e
            out.append((k,np.nanmean(ic),T(ic,y>0),np.nanmean(pic),T(pic,y>0),T(pic,e) if np.isfinite(pic[e]).sum()>5 else np.nan,T(pic,l),np.nanmean(top)*100,T(top,y>0)))
        print(b); print(pd.DataFrame(out,columns=['fact','ic','t','ic_after_mix','t_am','t_<2015','t_2015+','top10%_excess','t_top']).round(3).to_string(index=False))
