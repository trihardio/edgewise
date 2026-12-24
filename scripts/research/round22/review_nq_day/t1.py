from prep import *
for m in ["NQ","ES"]:
    d=load(m); print(m,len(d),d.time.iloc[0],d.time.iloc[-1],"dups",d.time.duplicated().sum())
    y=d.ny.dt.year; flat=(d.high==d.low); bad=(d[["open","high","low","close"]]<=0).any(axis=1)|(d.high<d[["open","close"]].max(axis=1)-1e-9)|(d.low>d[["open","close"]].min(axis=1)+1e-9)
    mins=d.ny.dt.hour*60+d.ny.dt.minute; rth=(mins>=570)&(mins<960)
    n=d[rth].groupby(d.ny[rth].dt.date).size()
    print(pd.DataFrame({"n":y.groupby(y).size(),"flat%":(flat.groupby(y).mean()*100).round(1),"bad":bad.groupby(y).sum()}).T.to_string())
    print("sessions",len(n),"full",(n==390).sum(),">=385",(n>=385).sum(),"odd:",[(str(k),v) for k,v in n.items() if v<385][:60])
    r=np.log(d.close/d.close.shift()).abs(); s=r[rth&(mins>570)]
    print("big 1m moves rth",[(str(d.ny[i])[:16],round(float(r[i])*100,2)) for i in s[s>0.012].index][:25])
