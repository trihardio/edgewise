from checks import *
import runb, sys
R,D=parts(); T=(R+D)/2; E3=book(T*3); E4=book(T*4,.8)
print('drawdown 1997-2003 size3/size4',stats(run(E3)['1997':'2003']),stats(run(E4)['1997':'2003']))
for l in(.45,.48,.52): r,p,_=rolling({'rot':R,'dip':D,'rot+dip':T},limit=l); show(f'rolling limit {l}',r); print({y:q for y,q in p.items() if y==2004 or q!=p[y-1]})
# bars: broken OHLC, repeated closes, big open gaps vs index
for t in A+[FUND[a] for a in A]:
    c,o,h,l=[raw[f][t].dropna() for f in('Close','Open','High','Low')]; bad=((o>h*1.001)|(o<l*.999)|(c>h*1.001)|(c<l*.999)|(o<=0)|(h==l)); same=(c.diff()==0)&(raw['Volume'][t].reindex(c.index)==0); print(t,'bad bars since 2004',int(bad['2004':].sum()),'flat zero-volume',int(same['2004':].sum()),end='; ')
print()
def half(r,yrs=10,n=4000,b=21):
    g=np.random.default_rng(0); x=np.log1p(r.values); i=g.integers(0,len(x)-b,(n,yrs*12)); s=x[(i[:,:,None]+np.arange(b)).reshape(n,-1)].cumsum(1); return round(100*float(((np.maximum.accumulate(np.maximum(s,0),1)-s).max(1)>=np.log(2)).mean()),1)
a=run(E3)['2004':]; print('chance of 50% fall in 10y: A',half(a)); 
u=(1+a).cumprod(); w=u<u.cummax(); print('longest days under water',int(w.groupby((~w).cumsum()).sum().max()))
al=lambda r,X:0
e,BR=runb.sleeve(); runb.BR=BR; W=runb.bookB((T*.65).assign(BTC=e*.35)*3,.6); b=runb.runB(W)['2018':]; show('B fixed .35/3',b); print('chance of 50% fall B',half(b))
show('B, bitcoin side costs 0.25%',runb.runB(W,bcost=.0025)['2018':])
q=[]; g=np.random.default_rng(2); n0=idx.get_loc(idx[idx>='2015-07'][0]); s0=stats(b)
for _ in range(200):
    s=int(g.integers(60,len(idx)-n0-60)); w=W*0; w.iloc[n0:]=np.roll(W.iloc[n0:].values,s,axis=0); z=stats(runb.runB(w)['2018':]); q.append((z['cagr'],z['sharpe']))
q=np.array(q,float); print('B shifted 5/50/95',np.percentile(q[:,0],[5,50,95]).round(1),np.percentile(q[:,1],[5,50,95]).round(2),'share >=',(q[:,0]>=s0['cagr']).mean(),(q[:,1]>=s0['sharpe']).mean())
X=CC.sub(cash,axis=0).assign(BTC=BR-cash).loc[b.index].fillna(0); y=(b-cash.reindex(b.index)).values; M=np.column_stack([np.ones(len(X)),X.values]); co=np.linalg.lstsq(M,y,rcond=None)[0]; h=y-M@co; Bi=np.linalg.inv(M.T@M); S=M*h[:,None]; print('B alpha vs six assets %/yr, t (White)',round(co[0]*25200,1),round(co[0]/np.sqrt((Bi@(S.T@S)@Bi)[0,0]),2))
