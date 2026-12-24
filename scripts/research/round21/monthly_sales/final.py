"""The version handed in: whole lots of 1,000 shares, NT$3.2m account (USD 100,000), NT$20 minimum commission. Writes returns_tw_sales_publication.csv (the no-lot chain stays in data/r_day_all.csv)."""
import lots,pickle,inspect; from lots import *
src=lots.s.replace("def book","def tbook"); a="v=w.pop(i)*O[i];"; assert src.count(a)==1; X=[]; ns=lots.__dict__; ns['X']=X; exec(src.replace(a,"X.append((t,i)); "+a),ns); tbook=ns['tbook']
d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); _,_,ch=pickle.load(open(H/'data/chain_both_day_all.pkl','rb')); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v)
for Y in W: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
vs=sorted({ch[Y] for Y in range(2015,2027)}); o=orders(d,None,speed=True,kinds=tuple({v[0] for v in vs}),W=W); L=dict(lot=1000,acct=3.2e6)
def run(**k):
    x=np.full(d.T,np.nan)
    for v in vs:
        r=lbook(d,o[v[0]],v[1],v[2],**L,**k)
        for Y in range(2015,2027):
            if ch[Y]==v: x[d.y==Y]=r[d.y==Y]
    return x
x=run(); print('handed in %.1f/%.2f/%.0f'%stat(x),years(x,d.y)); print('without 2023 %.1f/%.2f/%.0f'%stat(np.where(d.y==2023,np.nan,x)))
z=run(mult=2.); print('2x costs %.1f/%.2f/%.0f'%stat(z),years(z,d.y)); z=run(slip=.005); print('fills 0.5%% worse %.1f/%.2f/%.0f'%stat(z),years(z,d.y))
f=np.isfinite(x); pd.DataFrame(dict(date=d.days[f],ret=x[f])).to_csv(H/'returns_tw_sales_publication.csv',index=False)
T=[]
for v in vs:
    X.clear(); _,_,h=tbook(d,o[v[0]],v[1],v[2],detail=True,**L); e={}
    for t,i in h: e.setdefault(i,[]).append(t)
    for t,i in X:
        b=[q for q in e.get(i,()) if q<t]
        if b and ch.get(int(d.y[b[-1]]))==v: g=d.O[t,i]/d.O[b[-1],i]*(1-.004-2*tick(d.RO[t,i])/d.RO[t,i])-1-.001; T.append((g,b[-1],t))
T=np.array(T); print('trades',len(T),'winners %.1f%% average %.2f%% median %.2f%% sessions held %.0f'%((T[:,0]>0).mean()*100,T[:,0].mean()*100,np.median(T[:,0])*100,(T[:,2]-T[:,1]).mean()),'entry days',len(set(T[:,1])))
m=pd.Series(x[f],pd.DatetimeIndex(d.days[f])).groupby(lambda q:(q.year,q.month)).apply(lambda q:(1+q).prod()-1); print('months',len(m),'positive %.0f%%'%((m>0).mean()*100))
