"""1) Future data scrambled after a date must not change earlier weights. 2) Share-by-share account on real fund prices since 2010 must match."""
import warnings; warnings.filterwarnings("ignore")
import lib,sig,stack,s5,ens
from ens import *
def weights(): return cap_book((equal_risk(fam_dm())+equal_risk(fam_dip()))/2,4,.8)
W=weights()
if __name__=="__main__":
    T=pd.Timestamp("2015-08-20"); rng=np.random.default_rng(1); keep=(P.copy(),I.copy(),Y.copy())
    late=P.index>T
    for c in ("SPX","NDX","SOX","LTB","ITB","GLD"): P.loc[late,c]=rng.normal(0,.03,late.sum())
    for c in I: I.loc[late,c]=I.loc[late,c]*np.exp(rng.normal(0,.2,late.sum()))
    yl=Y.index>T
    for c in Y: Y.loc[yl,c]=Y.loc[yl,c].to_numpy()*np.exp(rng.normal(0,.05,yl.sum()))
    for m in(lib,sig,stack,s5,ens): m.Y=Y; m.P=P; m.I=I
    s5.RU=ens.RU=P[U]; s5.IU=ens.IU=I[U]
    W2=weights(); d=(W-W2).abs().sum(axis=1); print("scramble test: max weight difference up to the date",d[:T].max(),"| after",round(d[T:].mean(),2))
    Y0=pd.read_parquet(HERE/"data/yahoo.parquet"); w=W.loc["2010-04-01":]; fu=list(W.columns)
    op,cl,aj=[Y0[k][fu].reindex(w.index) for k in("Open","Close","Adj Close")]; f_=aj/cl; op=op*f_; cl=aj   # dividend-adjusted prices
    cash=1e5; sh=np.zeros(5); v=[]; tb=P["cash"].reindex(w.index).to_numpy() if 0 else keep[0]["cash"].reindex(w.index).to_numpy()
    for i in range(1,len(w)):
        cash*=1+tb[i]; o=op.iloc[i].to_numpy(); eq=cash+sh@o; tgt=eq*w.iloc[i-1].to_numpy()/o; tr=tgt-sh; cash-=tr@o+np.abs(tr)@o*FEE; sh=tgt; v.append(cash+sh@cl.iloc[i].to_numpy())
    a=pd.Series([1e5]+v,w.index).pct_change().dropna(); b=run_open(W)[0].reindex(a.index)
    print("account",st(a),"engine",st(b),"corr",round(a.corr(b),5),"largest daily gap",round((a-b).abs().max(),5))
