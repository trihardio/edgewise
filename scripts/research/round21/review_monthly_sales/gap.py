"""Why my rebuild differs from the lab: my engine with the lab's weights and yearly choices."""
from sim import *; import inspect
W0=pickle.load(open('../monthly_sales/data/learn2_w.pkl','rb')); W=weights(panel()); fx=pd.read_pickle('data/fixlab_all.pkl')
u=lambda w:w/np.linalg.norm(w); mix=W[2016]['mix']
f=lambda x:'%s/%s/%s'%tuple(float(v) for v in st(x))
for Y in W:
    fm,po=W0[Y]['fm'],W0[Y]['pos']; print(Y,'weights fm: correlation mine/lab %.2f'%np.corrcoef(W[Y]['fm'],fm)[0,1],end=' '); W[Y].update(fm=fm,pos=po,blend=u(fm)+u(mix),blendp=u(po)+u(mix))
print(); sc=scores(W); C_={**{Y:'blendp/40/4' for Y in range(2015,2020)},2020:'fm/10/8',**{Y:'fm/20/4' for Y in range(2021,2027)}}
R={v:run(sc,SC.index(v.split('/')[0]),int(v.split('/')[1]),int(v.split('/')[2])) for v in set(C_.values())}; x=pd.concat([R[v][R[v].index.year==Y] for Y,v in C_.items()]); x.to_pickle('data/mine_labw.pkl')
print('my engine, lab weights and choices',f(x),yrs(x),'corr',round(x.corr(fx),3))
print('2027 list, fm:',' '.join(codes[np.argsort(-np.nan_to_num(sc[max(sc)][0][3],nan=-9))[:20]]))
for n,q in(('lab repaired',fx),('mine',pd.read_pickle('data/chain_base.pkl'))): m=q.groupby([q.index.year,q.index.month]).apply(lambda z:(1+z).prod()-1); b=m.nlargest(6); y=len(q)/245; print(n,'without the six best months %.1f%% a year'%(((1+m.drop(b.index)).prod()**(1/y)-1)*100),'best months',[f'{a}-{b_}:{v*100:.0f}' for (a,b_),v in b.items()])
