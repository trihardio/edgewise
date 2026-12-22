from base import *
def wf(res,y0=2022,top=1,start="2020-10-01"):
    out=[];pk=[]
    for Y in range(y0,2027):
        sc={k:(lambda v:v.mean()/v.std())(x[start:f"{Y-1}-12-31"].astype(float)) for k,x in res.items()}
        b=sorted(sc,key=lambda k:-sc[k])[:top]; pk.append((Y,b[0])); out.append(sum(res[k][str(Y)].astype(float) for k in b)/top)
    return pd.concat(out),pk
if __name__=="__main__":
    res=pd.read_pickle(HERE/"out/wf.pkl"); g=pd.read_csv(HERE/"out/wf_grid.csv")
    print("sr median %.2f min %.2f max %.2f"%(g.sr.median(),g.sr.min(),g.sr.max()))
    for c in "wfdx": print(g.groupby(c)[["R","cagr","sr","dd"]].median().round(2).T.to_string())
    print(g.groupby("first")[["R","cagr","sr","dd"]].median().round(2).T.to_string())
    for top in (1,5,20,60):
        x,pk=wf(res,top=top); s=stat(x); print("top",top,{k:round(float(v),2) for k,v in s.items()},years(x)); 
        if top==1: print(pk)
