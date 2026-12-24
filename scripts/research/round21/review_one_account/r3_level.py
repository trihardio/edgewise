"""Which level is honest: book files used, costs the event books never paid, reviewer-corrected books, reviewer's own weights, small orders."""
import sys; from r2_net import *
sys.path[:0]=[R+'round16/p2_crypto',R+'round16/p2_data']; import lib
cls=np.array([lib.coin_class(s.split(':')[-1]) for s in syms]); mm=cls=='meme'
q2=np.where(mm,.0105,rates(False)); q1=rates(False)
D0,D1='2022-01-01','2026-11-30'; days=pd.date_range(D0,D1)
f=lambda s:100*((1+s).prod()**(365/len(s))-1); Y=lambda s:' '.join('%.1f'%(100*((1+v).prod()-1)) for _,v in s.groupby(s.index.year))
def show(t,s): e=(1+s).cumprod(); w=s[s.index.year!=2025]; print(f"{t:58s} {f(s):5.1f}% S{s.mean()/s.std()*365**.5:.2f} DD{100*(1-e/e.cummax().clip(lower=1)).max():.1f} | {Y(s)} | without 2025 {f(w):.1f}")
sumd=lambda x:pd.Series(x,S).groupby(S.normalize()).sum().reindex(days).fillna(0)
print('memecoins',mm[:len(z['syms'])].sum())
LAB={'flow_v2':'round19/flowbook/returns_flow_v2.csv','flow_machine':'round19/flowbook/returns_flow_machine.csv','ml_book':'round19/ml_crypto/returns_ml_chooser_gross1.csv','picker':'round19/ml_crypto/returns_ml_picker_chooser_gross1.csv','miner':'round20/review_alpha_miner/returns_miner_all_corrected.csv'}
B=books(); RAW={}; paid={}; c1={}; c2={}
for b in B:
    p=R+LAB[b] if b in LAB else L+f'R_{b}.csv'; RAW[b]=load(p).reindex(days); g,dW,j=B[b]
    c1[b]=sumd(np.abs(dW)@q1[j]); c2[b]=sumd(np.abs(dW)@q2[j])
    if b in LAB: paid[b]=c1[b]
    else:
        E=pd.read_parquet(L+f'E_{b}.parquet'); k=S.searchsorted(pd.DatetimeIndex(E.ts),side='right')-1; paid[b]=sumd(np.bincount(k,np.abs(E.dw)*E.rate,len(S)))
    o=RAW[b].dropna(); u=lambda x:x[o.index].mean()*36500
    print(f"{b:13s} file {f(o):.1f}% {Y(o)} | cost paid in its own test {u(paid[b]):.2f}, price list {u(c1[b]):.2f}, with memecoins 1% {u(c2[b]):.2f}")
RT=pd.DataFrame(RAW); A=RT.notna().astype(float); A=A.div(A.sum(axis=1),axis=0)
def saving(q,BB=B): 
    x=np.zeros((len(S),len(syms)),'f4'); s=np.zeros(len(S)); a6={b:A[b].reindex(S.normalize()).fillna(0).values for b in BB}
    for b in BB: g,dW,j=BB[b]; t=dW*a6[b][:,None]; s+=np.abs(t)@q[j]; x[:,j]+=t
    n=np.abs(x)@q; return sumd(s-n),x,sumd(n)
gn,x,net=saving(q2); g1,_,_=saving(q1)
print('saving a year, memecoins 1%%: %.2f by year %s; 0.15%%: %.2f'%(gn.mean()*36500,(gn.groupby(gn.index.year).sum()*100).round(2).tolist(),g1.mean()*36500))
labx=(RT.fillna(0)*A).sum(axis=1)-sum(A[b]*(c2[b]-c1[b]) for b in B if b not in('listing','unlock')); show('lab recipe, separate',labx); show('lab recipe, one account',labx+gn)
z0=load(H+'/../one_account/returns_shared_coin_account.csv').reindex(days); show('lab file',z0); print('gap to lab file corr',round((labx+gn).corr(z0),5),'mean abs',float((labx+gn-z0).abs().mean()))
cons=(RT.fillna(0)*A).sum(axis=1)-sum(A[b]*(c2[b]-paid[b]) for b in B); show('same files, every trade charged the claimed costs, separate',cons); show('  one account',cons+gn); show('  one account 2x costs',cons+gn-net)
# reviewer-corrected book files
# the lab's ML Book list is 1/1.482 of the size its return file has (r7_scale.py): put it right from here on
SC=1.482; g_,dW_,j_=B['ml_book']; B['ml_book']=(g_*SC,dW_*SC,j_); c1['ml_book']=c1['ml_book']*SC; c2['ml_book']=c2['ml_book']*SC; paid['ml_book']=c1['ml_book']
gn,x,net=saving(q2); g1,_,_=saving(q1); print('ML list at its right size: saving 1%% memes %.2f %s, 0.15%% %.2f'%(gn.mean()*36500,(gn.groupby(gn.index.year).sum()*100).round(2).tolist(),g1.mean()*36500))
_v={b:B[b] for b in B if b!='venue'}; print('  and venue may not cancel: 0.15%% %.2f; 0.03%% slippage %.2f'%(saving(q1,_v)[0].mean()*36500,saving(np.where(q1<.001,.0007,.0008),_v)[0].mean()*36500))
rp=pd.read_parquet(R+'round19/review_flowbook/data/roll_pick.parquet'); rr=rp.ret if 'ret' in rp else rp.iloc[:,0]; rr.index=pd.DatetimeIndex(rr.index).tz_localize(None).normalize(); print('roll_pick',f(rr[D0:D1]),Y(rr[D0:D1]))
RV=RT.copy(); RV['flow_v2']=rr.reindex(days)
show('  one account, Flow Book v2 = reviewer rolling',(RV.fillna(0)*A).sum(axis=1)-sum(A[b]*(c2[b]-paid[b]) for b in B)+gn)
for b,p in (('flow_machine','round19/review_flowbook/rebuilt_flow_machine.csv'),('ml_book','round19/review_ml_crypto/rebuilt_book_chooser.csv'),('picker','round19/review_ml_crypto/rebuilt_picker_chooser_with_december.csv'),('lean','round20/review_insider_crypto/returns_big_money_lean_rebuilt.csv')):
    v=load(R+p); v=v[~v.index.duplicated()].reindex(days); print(b,'reviewer',f(v.dropna()),Y(v.dropna())); RV[b]=v.where(RT[b].notna()).fillna(0).where(RT[b].notna())
fin=(RV.fillna(0)*A).sum(axis=1)-sum(A[b]*(c2[b]-paid[b]) for b in B); show('all books = reviewers rolling rebuilds, separate',fin); show('  one account',fin+gn); show('  one account 2x',fin+gn-net)
gv,_,nv=saving(q2,{b:B[b] for b in B if b!='venue'}); nv=nv+A['venue']*c2['venue']; show('  one account, venue list may not cancel (saved file)',fin+gv); show('  the same at 2x costs',fin+gv-nv); print('gain',(gv.groupby(gv.index.year).sum()*100).round(2).tolist(),round(gv.mean()*36500,2)); (fin+gv).rename('ret').rename_axis('date').to_csv('returns_shared_coin_account_corrected.csv')
# reviewer's own weights for ML Book and Winner Picker
def simW(W):
    T=pd.DataFrame(W,pd.date_range('2020-01-01',periods=len(W))-pd.Timedelta(days=1),list(z['syms'])); T=T.loc[:,(T!=0).any()]; g,c,dW,j,_=simT(T); return (g,dW,np.array(j)),daily(g-c)[D0:D1]
B2=dict(B); V=R+'round19/review_ml_crypto/data/'
for b,n in (('ml_book','F_chooser'),('picker','P_CHOOSER')):
    W=np.load(V+n+'.npy'); print(n,W.shape); B2[b],s=simW(W); show('reviewer weights '+n,s)
for q,t in ((q2,'1%'),(q1,'0.15%')): h=saving(q,B2)[0]; print('saving with reviewer weights for ML and picker, memecoins',t,round(h.mean()*36500,2),(h.groupby(h.index.year).sum()*100).round(2).tolist())
# five daily books alone in one account
A_=A; A=RT[D5].notna().astype(float)/5; h=saving(q2,{b:B[b] for b in D5}); print('five daily alone: saves',round(h[0].mean()*36500,2),'net cost',round(h[2].mean()*36500,2)); A=A_
# small orders
a=np.abs(x[A0:]); nz=a[a>0]; 
for eq in (1e4,1e5): t=nz*eq; print(f'account {eq:.0f}: orders a day {len(t)/len(days):.0f}, under $5 {np.mean(t<5):.2f} of orders, {t[t<5].sum()/t.sum():.3f} of turnover')
