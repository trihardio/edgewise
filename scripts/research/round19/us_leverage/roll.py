"""Rolling proof: each January pick mix, size and cap from earlier years only; trade the year; chain."""
from ens import *
import itertools
f=pickle.load(open(HERE/"data/fam.pkl","rb"))
MIX=[("dm",),("dip",),("tr",),("dm","dip"),("dip","tr"),("dm","ml"),("dm","dip","ml"),("dm","dip","ml","tr")]
SZ=[(1,.4),(1.5,.4),(2,.5),(3,.6),(4,.8)]
def cands(fee=FEE):
    W={}; o={}
    for c in MIX:
        E=sum(f[k] for k in c)/len(c)
        for k,tv in SZ: n=f"{'+'.join(c)}|{k}|{tv}"; W[n]=cap_book(E,k,tv); o[n]=run_open(W[n],fee)[0]
    return W,pd.DataFrame(o)
def stitch(W,pick):
    """Trade the picked weights as one account, so the switch in January also costs."""
    w=[]; 
    for y,n in pick.items(): w.append(W[n].loc[str(y)])
    first=min(pick); return pd.concat([W[pick[first]].loc[:str(first-1)]]+w)
if __name__=="__main__":
    W,C=cands(); C.astype("float32").to_parquet(HERE/"data/cands.parquet"); C=C.loc["1997":]; rows=[]
    for c in C: rows.append(("roll-cand",c,"2004",st(C[c],"2004")))
    full=C.loc["2004":]; print("median cand 2004+", {k:round(float(np.median([st(full[c])[k] for c in full])),2) for k in("cagr","sh","dd","vol")})
    for nm,sc in(("sharpe",s_sh),("cagr dd<30",s_gr(.30)),("cagr dd<40",s_gr(.40)),("cagr dd<50",s_gr(.50)),("cagr any",s_gr(1.))):
        for first in(2002,2004):
            _,p=rolling_pick(C,first,sc); wt=stitch(W,p); r,t=run_open(wt); z=st(r,str(first)); rows.append(("ROLL",f"{nm} from {first}",first,z))
            print(nm,first,list(z.values()),"13-18",st(r,"2013","2018")["sh"],"19+",st(r,"2019")["sh"],years(r[str(first):]).round(0).astype(int).tolist())
            if first==2004: print("   ",{y:v for y,v in p.items() if y==first or v!=p[y-1]})
    print("QQQ",st(R["NDX"],"2004"),"TQQQ",st(R["TQQQ"],"2004")); log(rows)
