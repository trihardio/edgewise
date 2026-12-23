from core import *
b,y0,c0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
A=panel(b); G=facts(A); U,S=scores(A,G); Rr=returns(A)
print(b,'universe/month by year',{f:int(U[[i for i,x in enumerate(A['fms']) if x[:4]==f]].sum(1).mean()) for f in sorted({x[:4] for x in A['fms']})})
rets={v:book(A,S[v[0]],Rr,v[1],v[2])[0] for v in VERS}
pd.to_pickle((A['ent'],rets),f'data/r1_{b}.pkl')
y=pd.to_datetime(A['ent']).year.values
for v in VERS: print(v,{k:round(z,2) for k,z in stat(rets[v][(y>=c0)]).items()})
c,ch=chain(rets,A,y0,c0); print('CHAIN',stat(c),years(c,A)); print(ch)
EW=np.array([np.nanmean(np.where(U[t],Rr[0][t],np.nan)) if U[t].any() else np.nan for t in range(A['T'])]); print('list gross',stat(EW[y>=c0]))
