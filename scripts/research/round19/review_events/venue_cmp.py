"""Compare own venue events and book with the lab's (run after the own rebuild), then stress the claim."""
import sys, importlib.util, venue as V
from venue import *
LAB=R/"scripts/research/round19/events"; sys.path.insert(0,str(P)); sys.path.insert(0,str(LAB))
import cx_krw as K
E=events(); L=K.paths(); off=T.get_loc(K.t[0])
a={(int(e.i),e.ven,e.sym) for e in E.itertuples()}; b={(e["i"]+off,e["venue"][0].upper(),e["sym"]) for e in L}
print("events own",len(a),"lab",len(b),"both",len(a&b)); print("own only",[(str(T0[i])[:10],v,s) for i,v,s in sorted(a-b)][:25]); print("lab only",[(str(T0[i])[:10],v,s) for i,v,s in sorted(b-a)][:25])
PK={2022:("U",3,True,False,False),2023:("U",3,True,False,False),2024:("U",3,True,False,False),2025:("UBC",30,True,True,False),2026:("UBC",14,True,True,False)}
ch=lambda E,**k: pd.concat([book(E,g[1],g[2],g[3],g[4],g[0],**k)[0][str(y)] for y,g in PK.items()])
x=ch(E); print("own book, lab picks",st(x),yr(x)); x.rename("ret").rename_axis("date").to_csv(D/"venue_labpicks.csv")
EL=pd.DataFrame([(e["i"]+off,e["venue"][0].upper(),e["sym"],J[e["sym"]],e["pre"],n) for n,e in enumerate(L)],columns="i ven sym j jump qv".split()); EL["qv"]=-EL.qv
x=ch(EL.sort_values(["i","qv"],ascending=[True,False]).reset_index(drop=True)); print("own book, lab events and order",st(x),yr(x))
rng=np.random.default_rng(1); Z=[]; Y=[]
for k in range(60):
    q=E.assign(z=rng.random(len(E))).sort_values(["i","z"]); x=ch(q); Z.append((1+x).prod()**(365/len(x))-1); Y.append((1+x["2025"]).prod()-1)
print("same-day order shuffled, 60 books: cagr 5/50/95%",np.percentile(Z,[5,50,95]).round(3),"2025",np.percentile(Y,[5,50,95]).round(2))
for sz in (.05,.02): x=ch(E,size=sz); print("size",sz,st(x),yr(x))      # no slot limit binds: every event taken
# every event, no slots: mean trade by year and version, with event-day clustering
for g in ((3,True,False),(3,True,True),(7,True,True),(14,True,True),(30,True,True),(14,False,True)):
    r=[]; 
    for e in E.itertuples():
        v=leg(e,*g)
        if v is not None: r.append((T0[e.i].year,str(T0[e.i])[:7],e.ven,v[-1]))
    d=pd.DataFrame(r,columns="y m ven r".split()); m=d[d.y>=2022].groupby("m").r.mean(); print("all events",g,"by year",d.groupby("y").r.mean().mul(100).round(1).to_dict(),"by venue 22+",d[d.y>=2022].groupby("ven").r.mean().mul(100).round(1).to_dict(),"t by month",round(m.mean()/m.std()*len(m)**.5,2))
c=pd.read_csv(D/"collide.csv",parse_dates=["t"]); bad=set(map(tuple,c[(c.ratio>3)|(c.ratio<.3)][["ven","sym"]].values)); q=E[[(v,s) not in bad for v,s in zip(E.ven,E.sym)]]; x=ch(q); print("without mismatched coins",bad,st(x))
