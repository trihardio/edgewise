"""months where the 10th was not the deadline: insurers and their parents may file until the 15th from January 2026; the January 2020 figures were due 15 February 2020. Also small accounts: TWD 80 minimum an order."""
from core import *; import warnings; warnings.simplefilter('ignore')
INS='2881 2882 2891 2885 2886 2887 2892 2880 2883 5880 2832 2850 2851 2852 2816 2867 2905 2207'.split()
for b,y0,c0 in(('sii',2004,2007),('otc',2012,2015)):
    A=panel(b); G=facts(A); U,S=scores(A,G); Rr=returns(A); yr=pd.to_datetime(A['ent']).year.values; fm=np.array(A['fms'])
    def run(S,**k): R={v:book(A,S[v[0]],Rr,v[1],v[2],**k)[0] for v in VERS}; c,ch=chain(R,A,y0,c0); s=stat(c); return f"{s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f} 2020:{(np.nanprod(1+c[yr==2020])-1)*100:.0f} 2026:{(np.nanprod(1+c[yr==2026])-1)*100:.0f}"
    print(b,'as is',run(S),flush=True); q=np.isin(A['codes'],INS); S1={k:v.copy() for k,v in S.items()}
    for v in S1.values(): v[np.ix_(fm>='2026-02',q)]=np.nan
    print(b,'late filers out from 2026',run(S1)); S2={k:v.copy() for k,v in S1.items()}; t=int(np.flatnonzero(fm=='2020-02')[0])
    for v in S2.values(): v[t]=np.where(np.isfinite(v[t-1])&(A['V'][t]>=1e7),v[t-1],np.nan)
    print(b,'and February 2020 ranked on the old figures',run(S2),flush=True)
    # minimum order fee: K names, account size in TWD
    K,kp,sc=(20,4,'mix') if b=='sii' else(40,2,'four'); H=book(A,S[sc],Rr,K,kp,detail=True)[2]; x,to=book(A,S[sc],Rr,K,kp); on=yr>=c0; prev={}
    base=stat(x[on])['cagr']; out=[]
    for acc in(3e5,1e6,3e6,1e7):
        z=x.copy(); prev={}
        for t,i,w,g in H:
            now=dict(zip(i,w)); fee=0
            for c in set(now)|set(prev):
                d=abs(now.get(c,0)-prev.get(c,0))
                if (c in now)!=(c in prev): fee+=max(80/acc-.0008*d,0)   # trims of held names are skipped on a small account
            z[t]-=fee; e=1+(w*g).sum(); prev={c:v*(1+gg)/e for c,v,gg in zip(i,w,g)}
        out.append((int(acc),round(stat(z[on])['cagr'],1)))
    print(b,f'{sc} {K}/{kp} without a minimum {base:.1f}; account in TWD, return a year',out,'orders a month',round(np.mean([len(set(i)) for _,i,_,_ in H]),1),'turnover both sides a month',round(to[on].mean(),2),flush=True)
