"""January picks of the cascade rebound, December added: reviewer's engine on the lab's 216 and the reviewer's 324 versions."""
from cascade import *
LOOK=((1,-.05),(1,-.07),(4,-.07),(4,-.09),(4,-.12),(12,-.10),(12,-.14),(24,-.12),(24,-.13),(24,-.18))
G=list(itertools.product(SIG,BUY,LOOK,(12,24,48,96))); R_={g:daily(trades(g[0],g[1],g[2][0],g[2][1],g[3])) for g in G}
lab=[g for g in G if g[0]!="mid" and g[2]!=(24,-.12)]; rev=[g for g in G if g[2]!=(24,-.13)]; print(len(lab),len(rev))
for y,e in ((2026,"2025-12-31"),(2027,"2026-11-30"),(2027,"2026-12-21")):
    s=pd.Series({g:(x[:e].mean()/x[:e].std()*365**.5 if x[:e].std()>0 else -9) for g,x in R_.items()})
    for n,q in (("lab 216",lab),("reviewer 324",rev)): print(y,"on data to",e,n); print(s[q].sort_values(ascending=False).head(3).round(3).to_string())
a=trades("mix","41-100",4,-.09,24)
for t,e,x,q,n in a:
    if T[t].year>=2023: print(T[t].strftime("%Y-%m-%d %H"),n,round(100*q[-1],1),end=" | ")
z=cum(SIG["mix"],4); k=T.get_loc(pd.Timestamp("2026-12-01",tz="UTC")); w=k+np.argsort(z[k:])[:6]; print("\nDecember worst 4h",[(str(T[i])[:13],round(100*z[i],2)) for i in w]); 
z2=cum(SIG["mid"],4); print("mid only",[(str(T[i])[:13],round(100*z2[i],2)) for i in w])
r=daily(a); print("2022 to Dec 21",st(r["2022":]))
