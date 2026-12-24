"""Claimed book with real order sizes: whole lots of `lot` shares and the NT$20 minimum commission, for an account of `acct` NT$ held at that size every day; and the gain over round 20's books at equal swings."""
import inspect,pickle,sim; from sim import *
s=inspect.getsource(sim.book); a="w[i]=v*(1-tc(i))/O[i]; lp[i]=O[i]"
assert s.count(a)==1 and s.count("x=min(g-v,cash);")==1 and s.count("only=None):")==1
s=s.replace("only=None):","only=None,lot=1,acct=1e9):").replace(a,"n=v/eq*acct//(RO[i]*lot)*lot\n                if n<=0: continue\n                v=n*RO[i]*eq/acct; "+a+"; cash-=max(0,20-fee*v/eq*acct)*eq/acct")
s=s.replace("x=min(g-v,cash);","x=min(g-v,cash); x=x/eq*acct//(RO[i]*lot)*lot*RO[i]*eq/acct;")
exec(s.replace("def book","def lbook"))
if __name__=='__main__':
    d=load(); W=pickle.load(open(H/'data/learn2_w.pkl','rb')); _,_,ch=pickle.load(open(H/'data/chain_both_day_all.pkl','rb')); mw=np.array([1/6 if k in('sue','rec','acc1','yoy','ep','mom6') else 0 for k in FL]); u=lambda v:v/np.linalg.norm(v)
    for Y in W: W[Y]['blend']=u(W[Y]['fm'])+u(mw); W[Y]['blendp']=u(W[Y]['pos'])+u(mw)
    vs=sorted({ch[Y] for Y in range(2015,2027)}); o=orders(d,None,speed=True,kinds=tuple({v[0] for v in vs}),W=W)
    for acct,lot in((1e9,1),(3.2e6,1),(3.2e6,1000),(1e7,1000)):
        R={v:lbook(d,o[v[0]],v[1],v[2],lot=lot,acct=acct) for v in vs}; x=np.full(d.T,np.nan)
        for Y in range(2015,2027): x[d.y==Y]=R[ch[Y]][d.y==Y]
        print(f'account NT${acct:,.0f} lot {lot}: %.1f/%.2f/%.0f'%stat(x),years(x,d.y),flush=True)
    new=pd.read_csv(H/'returns_tw_sales_publication.csv',index_col=0,parse_dates=True).ret; rv=H.parents[1]/'round20/review_asia_stocks'
    rd=lambda f:pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0]; z=pd.concat([new,rd(rv/'returns_tw_sales_main_corrected.csv'),rd(rv/'returns_tw_sales_tpex_corrected.csv')],axis=1,keys=['new','main','otc']).dropna(); old=z[['main','otc']].mean(axis=1); f=lambda r:'%.1f/%.2f/%.0f'%stat(r.values)
    print('half main half second board (round 20, reviewed)',f(old),'| new',f(z.new),'| corr %.2f'%z.new.corr(old)); e=z.new*old.std()/z.new.std()-old; g=e.groupby(e.index.year).sum()*100
    print('gain at equal swings, points a year %.1f t %.1f'%(e.mean()*24400,e.mean()/e.std()*len(e)**.5),{int(k):round(v) for k,v in g.items()},'without best year %.1f'%g.drop(g.idxmax()).mean())
    c=pd.read_csv(H/'data/r_month_old27.csv',index_col=0,parse_dates=True).ret; q=pd.concat([new,c],axis=1,keys=['n','c']).dropna(); e=q.n*q.c.std()/q.n.std()-q.c; print('gain over round 20 rule in the same simulator, equal swings %.1f t %.1f'%(e.mean()*24400,e.mean()/e.std()*len(e)**.5),{int(k):round(v*100) for k,v in e.groupby(e.index.year).sum().items()})
