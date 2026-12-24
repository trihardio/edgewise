"""Insider Scorecard bought in the evening: the nine months (2024-01..09) that were not on disk when the settings were fixed."""
from us import *
import ins
k=np.load(D/"ah_book_2024-01_2026-03.npz"); print(k.files); x,B=ins.load(); b=ins.book(x,B)[0]
m=(days>=np.datetime64("2024-01-01"))&(days<np.datetime64("2024-10-01")); n=(days>=np.datetime64("2024-10-01"))&(days<np.datetime64("2026-04-01"))
for q in k.files:
    r=k[q]
    if r.shape!=b.shape or "ins" not in q: continue
    for tag,u in (("untouched 9 months",m),("first 18",n)): d=(r-b)[u]; mo=pd.Series(d).groupby(mon[u]).sum(); print(q,tag,"points a year",(d.mean()*25200).round(1),"t",(d.mean()/d.std()*len(d)**.5).round(1),"months better",int((mo>0).sum()),"of",int((mo!=0).sum()),"| return over the span",(100*(np.prod(1+r[u])-1)).round(1),"v",(100*(np.prod(1+b[u])-1)).round(1))
