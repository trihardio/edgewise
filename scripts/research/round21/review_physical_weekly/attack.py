from farm import *
L=H.parent/"physical_weekly"; s=lambda y:round(float(y.mean()/y.std()*ANN),2); lf=lambda n:pd.read_csv(L/n,parse_dates=["date"]).set_index("date").ret
# --- grain: the lab's positions on my P&L, and prices against Yahoo
B=Fut(); Q=pd.read_parquet(L/"data/book_w.parquet"); Q.index=Q.index.astype("datetime64[ns]"); Q=Q.reindex(B.days)[MK].fillna(0); y=B.pnl(Q)["1995-01-05":]; g=lf("returns_grain_flow.csv")
print("GRAIN lab file",st(g)[0]); print("lab weights, my P&L",st(y)[0],"max daily gap",round((y-g).abs().max(),5))
yf=pd.read_parquet(D/"yf.parquet"); yf.index=yf.index.astype("datetime64[ns]"); YC=pd.DataFrame({m:yf[f"Adj Close|{t}"] for m,t in dict(CORN="ZC=F",SOYBEAN="ZS=F",SOYMEAL="ZM=F",SOYOIL="ZL=F",WHEAT="ZW=F",REDWHEAT="KE=F").items()}).pct_change(fill_method=None)
for a,b in (("2001","2009"),("2010","2017"),("2018","2024-03"),("2024-04","2026")):
    print(a,b,"corr with Yahoo front month",{m:round(B.r[m][a:b].corr(YC[m][a:b]),2) for m in MK},"next day",{m:round(B.r[m][a:b].corr(YC[m].shift(1)[a:b]),2) for m in ("CORN","WHEAT")})
yy=B.pnl(Q); yq=(Q.shift(2).fillna(0)*YC.reindex(B.days).clip(-.12,.12).fillna(0)).sum(axis=1)-(B.pnl(Q,0)-B.pnl(Q,1)); print("lab weights on Yahoo front months 2001 on (roll gaps left in)",st(yq["2001":])[0],"own file same days",st(yy["2001":])[0])
yr=(1+g).groupby(g.index.year).prod()-1
def drop(y,ys): return s(y[~y.index.year.isin(ys)])
print("without 2010, 2020",drop(g,[2010,2020]),"without 2010,2020,2009",drop(g,[2010,2020,2009]),"years up",int((yr>0).sum()),len(yr))
rng=np.random.default_rng(1)
def boot(y,b=126,n=4000):
    v=y.values; k=int(np.ceil(len(v)/b)); i=rng.integers(0,len(v)-b,(n,k))[:,:,None]+np.arange(b); z=v[i].reshape(n,-1)[:,:len(v)]; q=z.mean(1)/z.std(1)*ANN; return np.round(np.percentile(q,[2.5,50,97.5]),2),round(float((q<=0).mean()),4)
print("grain Sharpe by half-year blocks 2.5/50/97.5%, share below 0",boot(g))
# contributions
h=Q.shift(2).fillna(0); c=(h*B.r.fillna(0))["1995":]; print("sum by market %",(100*c.sum()).round(0).to_dict(),"long side",round(100*c.where(h["1995":]>0).sum().sum()),"short side",round(100*c.where(h["1995":]<0).sum().sum()))
print("yearly turnover x",round(h.diff().abs().sum(axis=1)["1995":].mean()*252,1),"costs % a year",round(100*(B.pnl(Q,0)-B.pnl(Q,1))["1995":].mean()*252,2),"mean gross",round(h["1995":].abs().sum(axis=1).mean(),2))
for l in (2,3,7,12,22): print("lag",l,s(B.pnl(Q,1,l)["1995":]),end="; ")
print()
# --- farm: the lab's positions, positions carried as they are really held
F=Farm(); W=pd.read_parquet(L/"data/farm_w.parquet"); W.index=W.index.astype("datetime64[ns]"); print("lab baskets",list(W)); W.columns=["fert3","fert8","mach","chem"]; f=lf("returns_farm_suppliers.csv"); print("FARM lab file",st(f)[0])
n2=pd.DataFrame({k:F.r[[c for c in v if c in F.r]].notna().sum(axis=1)>=2 for k,v in BK.items()})
lab_x=pd.DataFrame({k:(F.R[k]-F.BE[k]*F.spy).where(n2[k]) for k in BK}); W=W.reindex(F.days).ffill(limit=5).fillna(0); hw=W.shift(2).fillna(0)
y_lab=(hw*lab_x.fillna(0)).sum(axis=1)-(hw.diff().abs()*.0016+hw.abs()*.01/252).sum(axis=1); print("lab weights, lab's P&L formula on my Yahoo data",st(y_lab[f.index[0]:])[0],"corr",round(y_lab.corr(f),4))
y1=F.pnl(W)[f.index[0]:]; y2=F.pnl(W,2)[f.index[0]:]; a,yr=st(y1); print("lab weights, bills charged on net money, hedge traded at its true size",a); print((100*yr).round(0).astype(int).to_dict()); print("2x",st(y2)[0]); y1.to_frame("ret").to_csv(D/"farm_labw_fixed.csv")
b=y1.copy(); print("farm bootstrap",boot(f),"fixed",boot(y1)); print("fixed: without best two years",drop(y1,list(yr.nlargest(2).index)))
hs=(hw*F.BE.shift(2).fillna(0)).sum(axis=1); print("mean basket net",round(hw.sum(axis=1)["2000":].mean(),2),"gross",round(hw.abs().sum(axis=1)["2000":].mean(),2),"hedge",round(hs["2000":].abs().mean(),2)); j=pd.concat([y1,F.spy],axis=1).dropna(); print("beta to SPY",round(np.polyfit(j.iloc[:,1],j.iloc[:,0],1)[0],3))
