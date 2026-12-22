import numpy as np, pandas as pd, duckdb
z=np.load('data/panel.npz',allow_pickle=False); days,ciks,R,P,DV,LAST,SRC,YS=[z[k] for k in('days','ciks','R','P','DV','LAST','SRC','YS')]
T,N=R.shape; tk=duckdb.sql("select * from 'data/tk.parquet'").df()
for s in ('SIVB','ATVI','TWTR','BBBY','FRC','OSTK','LEHMQ','SHLD','GNC','HTZ','META','AAPL','GME'):
    for ci in tk[(tk.tk==s)&(tk.n>20)].cik:
        j=np.searchsorted(ciks,ci)
        if j<N and ciks[j]==ci:
            f=np.flatnonzero(np.isfinite(P[:,j])); print(s,ci,YS[j] or '-',days[f[0]],days[LAST[j]],'first %.2f last %.4f'%(P[f[0],j],P[f[-1],j]),'x%.4g'%np.prod(1+R[:,j].astype('f8')),len(f))
yr=days.astype('datetime64[Y]').astype(int)+1970
Pf=pd.DataFrame(P).ffill(limit=10).values
out=[]
for y in range(2011,2027):
    a=np.flatnonzero(yr==y); s=a[0]-1; w=np.cumprod(1+R[a].astype('f8'),0)[-1]
    row=[y]
    for nm,mk in (('dead',SRC==0),('yh',SRC==1)):
        ok=mk&(Pf[s]>3)&(LAST>=s); row+=[int(ok.sum()),round(np.mean(w[ok])-1,3),round(np.median(w[ok])-1,3),round(w[ok].max(),1)]
    out.append(row)
print(pd.DataFrame(out,columns=['y','nD','meanD','medD','maxD','nY','meanY','medY','maxY']).to_string(index=False))

Pp=pd.DataFrame(P).ffill(limit=10).shift(1).values; tkk=tk.sort_values('b').drop_duplicates('cik',keep='last').set_index('cik').tk
for nm,m in (('Y',SRC==1),('D',SRC==0)):
    i,jj=np.nonzero((R>2)&(Pp>3)&m); o=np.argsort(-R[i,jj])[:14]; print(nm,len(i),' | '.join(f"{days[i[q]]} {tkk[ciks[jj[q]]]} {Pp[i[q],jj[q]]:.2f}>{P[i[q],jj[q]]:.2f} +{R[i[q],jj[q]]:.0f}x" for q in o))
