"""Yearly choice (best Sharpe on 2013 to last year) inside each family; paired monthly difference between publication day and monthly control for every version."""
from sim import *; import pickle,sys
OLD=('sue','four','mix'); FAM=(('old27',OLD,(1,2,4)),('refit',('pos','fm'),(1,2,4,8)),('blend',('blend','blendp'),(1,2,4,8)),('all',OLD+('pos','fm','blend','blendp'),(1,2,4,8))); keep={}
for a in sys.argv[1:]:
    days,y,o=pickle.load(open(H/f'data/main_{a}.pkl','rb')); keep[a]=(days,y,o)
    for tag,ks,kps in FAM:
        r,ch=chain({k:np.where(y>=2013,v[0],np.nan) for k,v in o.items() if k[0] in ks and k[2] in kps},y,2015); print(a,tag,'%.1f/%.2f/%.0f'%stat(r),years(r,y),'| 2027',ch[2027],'picks',sorted({str(v) for v in ch.values()})[:5]); pickle.dump((days,r,ch),open(H/f'data/chain_{a}_{tag}.pkl','wb'))
if 'both_day' in keep and 'both_month' in keep:
    days,y,A=keep['both_day']; _,_,B=keep['both_month']; mo=pd.to_datetime(days).to_period('M'); q=y>=2014; D={}
    for k in A: D[k]=pd.Series(np.where(q,np.log1p(A[k][0])-np.log1p(B[k][0]),np.nan)).groupby(mo).sum(min_count=5)
    D=pd.DataFrame(D); z=D.mean(1).dropna(); print('publication day less monthly, mean of all',D.shape[1],'versions: %.2f points a year, t %.1f; versions ahead %.0f%%'%(z.mean()*1200,z.mean()/z.std()*len(z)**.5,(D.mean()>0).mean()*100),'by year',(z.groupby(z.index.year).sum()*100).round(1).to_dict())
    for fam in('mix','fm','pos','blend','blendp'): w=D[[k for k in A if k[0]==fam]].mean(1).dropna(); print('  ',fam,round(w.mean()*1200,2),'t',round(w.mean()/w.std()*len(w)**.5,1))
