"""walk from my rebuild to the lab's number, one convention at a time"""
from core import *
def labfacts(A,G,sue=False,rec=False,mom=False):
    G=dict(G); R=pd.DataFrame(A['rev']); PY=pd.DataFrame(A['py']); yoy=(R/PY-1).where(PY>0); per={p:i for i,p in enumerate(A['per'])}; idx=np.array([per.get(str(pd.Period(f)-1),-1) for f in A['fms']]); al=lambda v:np.where((idx>=0)[:,None],v.values[idx],np.nan)
    h=yoy.shift(1).rolling(12,min_periods=8)
    if sue: s=al((yoy-h.mean())/h.std()); G['sue']=np.where(np.isfinite(s),s,np.nan)
    if rec: G['rec']=al(R/R.shift(1).rolling(24,min_periods=12).max())
    if mom: C=np.where(A['C']>0,A['C'],np.nan); m=np.full(C.shape,np.nan); m[6:]=C[6:]/C[:-6]-1; G['mom6']=m
    return G
def scores2(A,G,amin=1e7):
    U=(A['V']>=amin); r={k:rank(v,U&np.isfinite(v)) for k,v in G.items() if v is not None}; ok=np.isfinite(r['sue']); import warnings; warnings.simplefilter('ignore')
    m=lambda ks:np.where(ok,np.nanmean([r[k] for k in ks if k in r],0),np.nan); return U&ok,{'sue':np.where(ok,r['sue'],np.nan),'four':m(SALES),'mix':m(SALES+('ep','mom6'))}
def halts(A,Rr):
    r,gone,cb,cs,px=Rr; o=np.isfinite(np.where(A['O']>0,A['O'],A['Ce'])); r=r.copy(); gone=gone.copy(); q=o[:-1]&~(A['listed'][1:]); r[:-1][q]=-.3; gone[:-1][q]=True; return r,gone,cb,cs,px
if __name__=='__main__':
    for b,y0,c0 in(('sii',2004,2007),('otc',2012,2015)):
        A=panel(b); G=facts(A); Rr=returns(A)
        def run(tag,G,Rr,sc=scores,**k):
            U,S=sc(A,G); c,ch=chain({v:book(A,S[v[0]],Rr,v[1],v[2],**k)[0] for v in VERS},A,y0,c0); s=stat(c); print(f"{b} {tag:48s} {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}",years(c,A),sorted({'_'.join(map(str,v)) for v in ch.values()}),flush=True)
        run('mine',G,Rr); run('+ next name when limit-up',G,Rr,fill_next=True); G1=labfacts(A,G,sue=True,rec=True); run('+ facts need 8/12 months',G1,Rr,scores2,fill_next=True)
        G2=labfacts(A,G,True,True,True); run('+ momentum on raw prices',G2,Rr,scores2,fill_next=True); run('+ a halted name counts as gone, -30%',G2,halts(A,Rr),scores2,fill_next=True)
