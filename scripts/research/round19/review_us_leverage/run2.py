from checks import *
R,D=parts(); T=(R+D)/2; E=book(T*3); S='2004'
fc=(1+FO)*(1+FI)-1; so=pd.DataFrame({t:LEV[t]*ON[t].fillna(0) for t in A}); show('fund open = L x ETF gap',acct(E,fo=so,fi=((1+fc)/(1+so)-1).fillna(0))[S:])
one=lambda E:run(E/LV,lev=False)
show('same weights in 1x',one(E)[S:])
f3={'rot':R,'dip':D,'rot+dip':T}
for lim in(.3,.4,.5,1.): 
    r,p,EE=rolling(f3,limit=lim); show(f'rolling, 3 mixes x5, DD<={lim}',r)
    if lim==.5: r.rename('ret').rename_axis('date').to_csv('data/A_rolling.csv'); print({y:q for y,q in p.items() if y==2004 or q!=p[y-1]}); print(yearly(r))
show('rolling 2x cost',rolling(f3,cost=.001)[0])
show('rotation only, size3',run(book(R*3))[S:]); show('dips only, size3',run(book(D*3))[S:])
# passive baselines through the same machine: always hold the five by 1/vol (no signals)
iv=(1/V60); iv=iv.div(iv.sum(axis=1),axis=0).fillna(0); H=norm(iv)
for k in(1.5,2,3): show(f'hold all five 1/vol, size{k}',run(book(H*k))[S:])
q=pd.DataFrame(0.,idx,A); q['QQQ']=(.2/V32.QQQ).fillna(0); q=norm(q); 
for k in(1.5,2,3): show(f'hold QQQ vol target, size{k}',run(book(q*k))[S:])
eqv=pd.DataFrame(0.,idx,A)
for t in('QQQ','SMH','SPY'): eqv[t]=(1/3*.2/V32[t]).fillna(0)
eqv=norm(eqv); show('hold 3 tech/US, size3',run(book(eqv*3))[S:])
for a,b in(('2004','2012'),('2013','2026')): show(f'  5 1/vol size3 {a}-{b}',run(book(H*3))[a:b]); show(f'  engine {a}-{b}',run(E)[a:b])
def alpha(r,X):
    X=X.reindex(r.index).fillna(0); y=(r-cash.reindex(r.index)).values; M=np.column_stack([np.ones(len(X)),X.values]); b=np.linalg.lstsq(M,y,rcond=None)[0]; h=y-M@b; s=M*h[:,None]; V=s.T@s
    for l in range(1,11): G=s[l:].T@s[:-l]; V=V+(1-l/11)*(G+G.T)
    Bi=np.linalg.inv(M.T@M); return round(b[0]*25200,1),round(b[0]/np.sqrt((Bi@V@Bi)[0,0]),2)
X5=CC.sub(cash,axis=0); hb=run(book(H*3))-cash; qb=run(book(q*3))-cash
e=run(E); print('alpha vs 5 assets',alpha(e[S:],X5),'2004-12',alpha(e[S:'2012'],X5),'2013+',alpha(e['2013':],X5))
X7=X5.copy(); X7['H']=hb; X7['Q']=qb; print('alpha vs 5 assets + both vol-targeted holds',alpha(e[S:],X7),'2013+',alpha(e['2013':],X7))
print('dip part alone vs 5 assets',alpha(run(book(D*3))[S:],X5),' rotation',alpha(run(book(R*3))[S:],X5))
