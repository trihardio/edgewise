from final_a import *
rd=lambda n: pd.read_csv(HERE/f"returns_{n}.csv",index_col=0,parse_dates=True).ret
a=rd("listing_short"); b=rd("unlock_short"); ba=rd("unlock_short_all"); c=rd("delist_short"); a.index=a.index.tz_localize(None); 
for s in (b,ba,c): s.index=s.index.tz_localize(None) if s.index.tz is not None else s.index
D_=pd.DataFrame({"list":a,"unl":b,"unla":ba,"del":c}).fillna(0)["2022-01-01":END]; print(D_.corr().round(2).to_string())
def boot(x,lev,n=3000,L_=20):
    r=np.random.default_rng(1); v=(x*lev).to_numpy(); m=365; i=r.integers(0,len(v)-L_,(n,m//L_+1)); p=v[(i[:,:,None]+np.arange(L_)).reshape(n,-1)[:,:m]]; e=np.cumprod(1+p,axis=1); dd=(1-e/np.maximum.accumulate(np.c_[np.ones(n),e],axis=1)[:,1:]).max(1); return "year: 5%% %.0f median %.0f, loss chance %.0f%%, half lost at some point %.1f%%"%((np.percentile(e[:,-1],5)-1)*100,(np.median(e[:,-1])-1)*100,(e[:,-1]<1).mean()*100,(e.min(1)<.5).mean()*100)
for n,x in {"listing":D_.list,"unlock known x2":D_.unl,"listing + unlock":D_.list+D_.unl,"listing + unlock all":D_.list+D_.unla}.items():
    for lev in (1,2): p(f"{n} {lev}x",x*lev); print("     ",boot(x,lev))
(D_.list+D_.unl).rename("ret").rename_axis("date").round(8).to_csv(HERE/"returns_listing_plus_unlock.csv")
v={k:(lambda z:z.mean()/z.std())(r["2020-10-01":].astype(float)) for k,r in res.items()}; print("pick for 2027:",sorted(v,key=lambda k:-v[k])[:3])
g=pk[-1][1]; inf=[]; T,M=trades(*g); book(T,M,.01,.1,1.,H.mix,1.5,end=END,info=inf); q=np.array(inf); q=q[q[:,0]>18993]; print("2026 rule since 2022: gross mean %.2f max %.2f, open mean %.0f max %.0f"%(q[:,1].mean(),q[:,1].max(),q[:,2].mean(),q[:,2].max()),"trades/yr",T[T.t>='2022'].groupby(T.t.dt.year).size().to_dict(),"hold days",(T.d1-T.d0).mean().round(1))
p("fixed 2026 rule, 2021-26",book(T,M,.01,.1,1.,H.mix,1.5,end=END)["2021":]); print("worst R",T.R.nsmallest(3).round(2).tolist())
# is the trade big enough to fill? median daily volume of the coins traded, by year
z=T.merge(t[["key","day","qv"]],left_on=["key","d0"],right_on=["key","day"]); print("median 14d volume $m by year",(z.groupby(z.t.dt.year).qv.quantile([.1,.5]).unstack()/1e6).round(1).T.to_dict())
