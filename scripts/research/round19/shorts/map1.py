from base import *
P,u=load(); f=first_dates(u); f.to_csv(HERE/"out/first_dates.csv")
o,c=P["open"],P["close"]; ret=(o.shift(-1)/o-1).fillna(c/o-1); fp=P["fund_pnl"].fillna(0)
print(len(u), f.isna().sum().to_dict(), (f.own0-f.born).dt.days.describe().round(0).to_dict())
btc=ret["binance:BTCUSDT"]; med=P["qv"].rolling(30,min_periods=3).median().shift(1)
alt=ret.where((P["qv"].rolling(30,min_periods=20).median().shift(1).rank(axis=1,ascending=False)<=100)).mean(axis=1)
net=ret-fp
for nm in ("born","own0","spot0"):
    age=pd.DataFrame({k:(o.index-f[nm][k]).days if pd.notna(f[nm][k]) else np.nan for k in o},index=o.index).where(ret.notna())
    if nm=="own0": age=age.where((f.own0-f.born).dt.days.reindex(o.columns)<30)
    rows=[]
    for a,b in ((1,3),(3,7),(7,14),(14,30),(30,60),(60,90),(90,180),(180,365),(365,3000)):
        m=(age>=a)&(age<b)&(med>5e5)
        x=net.where(m); ex=x.sub(alt,axis=0)
        cnt=m.sum(axis=1)
        d=ex.mean(axis=1)[cnt>=3]
        rows.append([f"{a}-{b}",round(cnt["2021":].mean(),1),round(x.mean(axis=1)[cnt>=3].mean()*1e4,1),round(d.mean()*1e4,1),round(d.mean()/d.std()*len(d)**.5,1)]+[round(d[str(y)].mean()*1e4) if len(d[str(y)])>20 else None for y in range(2020,2027)]+[round(fp.where(m).mean(axis=1).mean()*1e4,1)])
    print(nm); print(pd.DataFrame(rows,columns="age n net_bp ex_alt_bp t 20 21 22 23 24 25 26 fund".split()).to_string(index=False))
