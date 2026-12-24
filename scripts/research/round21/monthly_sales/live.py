"""What the claimed book holds after the last day on file, and what it would buy at the next open. Needs fresh stamps.py + build.py. Writes data/live.csv."""
from sim import *; import pickle
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); _,_,ch=pickle.load(open(H/'data/chain_both_day_all.pkl','rb')); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v)
for Y in W: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
k,K,kp=ch[2026]; o=orders(d,None,speed=True,kinds=(k,),W=W); r,tn,h=book(d,o[k],K,kp,detail=True); print('version',ch[2026],'for 2027',ch[2027],'last day',d.days[-1]); print('weights 2027',dict(zip(FL,(W[2027]['fm']*1000).round(1))))
print('bought in December 2026:',[(str(d.days[t]),d.codes[i]) for t,i in h if d.days[t]>=np.datetime64('2026-12-01')]); top=[i for i in o[k][-1][:K] if i>=0]; pd.DataFrame(dict(rank=range(1,len(top)+1),code=d.codes[top],board=np.where(d.board[-1][top]==1,'TPEx','TWSE'),close=d.RC[-1][top],sue=d.sue[-1][top].round(2),yoy=d.yoy[-1][top].round(2))).to_csv(H/'data/live.csv',index=False); print('top now',list(d.codes[top]))
q=d.days>=np.datetime64('2026-12-01'); print('December 2026 so far %.1f%%'%((np.nanprod(1+r[q])-1)*100))
