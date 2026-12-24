from farm import *
L=H.parent/"physical_weekly/data"; a,r,rf=prices(); d={}
for f in ("px","px2"):
    p=pd.read_parquet(L/f"{f}.parquet"); p.index=p.index.astype("datetime64[ns]"); d.update({c.split("|")[0]:p[c] for c in p if c.endswith("|Close")})
for n in sorted({x for v in BK.values() for x in v}|{"SPY"}):
    if n not in d: print(n,"NOT in lab data"); continue
    q=d[n].dropna(); lr=q.pct_change(); m=r[n].dropna(); j=pd.concat([lr,m],axis=1).dropna(); e=(j.iloc[:,0]-j.iloc[:,1]).abs()
    print(n,"lab",str(q.index[0])[:10],len(q),"mine",str(a[n].first_valid_index())[:10],a[n].notna().sum(),"days off by >0.1%:",int((e>.001).sum()),"biggest",e.nlargest(3).round(3).to_dict() if e.max()>.001 else "")
B=Fut(); yf=pd.read_parquet(D/"yf.parquet"); yf.index=yf.index.astype("datetime64[ns]")
print("weekly-return correlation file vs Yahoo, and daily lead/lag, 2010-17")
for m,t in dict(CORN="ZC=F",SOYBEAN="ZS=F",SOYMEAL="ZM=F",SOYOIL="ZL=F",WHEAT="ZW=F",REDWHEAT="KE=F").items():
    y=yf[f"Close|{t}"]; o=[]
    for a0,b0 in (("2001","2009"),("2010","2013"),("2014","2017"),("2018","2024-03"),("2024-04","2026")):
        u=B.r[m][a0:b0]; v=y.pct_change(fill_method=None).reindex(B.days)[a0:b0]; w=pd.concat([u.rolling(5).sum(),v.rolling(5).sum()],axis=1).dropna(); w=w[w.abs().max(axis=1)<.25]; o.append((a0,[round(u.corr(v.shift(k)),2) for k in (-1,0,1)],round(w.corr().iloc[0,1],2),"yahoo flat days",int((v==0).sum()),"file flat",int((u==0).sum()),"file sd",round(u.std()*ANN,2),"yahoo sd",round(v.std()*ANN,2)))
    print(m,*o,sep="\n   ")
