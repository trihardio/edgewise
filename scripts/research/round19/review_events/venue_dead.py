"""Upbit KRW listings later delisted are missing from the live list. Add the ones the public notices name (entry 00:00 UTC two dates after the notice)."""
from venue import *
M={'IP':'2025-08-08','OMNI':'2025-07-29','RVN':'2025-06-05','SOPH':'2025-05-28','OM':'2025-05-21','BONK':'2024-11-20','DRIFT':'2024-11-08','UXLINK':'2024-09-03','GAL':'2024-07-11','STG':'2024-05-30','BLUR':'2023-06-27'}
E=events(); add=[]
for c,d in M.items():
    for s in B2S.get(c,[]):
        i=T0.searchsorted(pd.Timestamp(d)+pd.Timedelta(days=2)); j=J[s]
        if not np.isfinite(op[i,j]) or i-first[j]<504 or np.nansum(np.asarray(qv[i-72:i,j]))<3e6: continue
        e=(i,"U",s,j,float(cl[i-1,j]/op[i-72,j]-1),np.nansum(np.asarray(qv[i-72:i,j]))); add.append(e)
A=pd.DataFrame(add,columns=E.columns); 
for e in A.itertuples(): print(e.sym,T0[e.i].date(),[round(100*leg(e,H,True,True)[-1],1) for H in (3,7,30)])
F=pd.concat([E,A]).sort_values(["i","qv"],ascending=[True,False]).reset_index(drop=True); c,pk,tr,G=roll(F); print("rolling with delisted added",pk,st(c),yr(c)); print("UB3",st(G["UB",3,True,True,False][0]["2022":]))
import venue as V, cascade as C
def show(EE,n):
    c,pk,_,G=roll(EE); r={g:x[0] for g,x in G.items()}; av=sum(r.values())/len(r); top=[]
    for y in range(2022,2027):
        s=sorted(r,key=lambda g:-(r[g][:str(y-1)].mean()/(r[g][:str(y-1)].std()+1e-9)))[:20]; top.append(sum(r[g] for g in s)[str(y)]/20)
    top=pd.concat(top); print(n,"| 1 pick",st(c),"2025 pick",pk[2025],"| top 20",st(top),yr(top),"| all 128",st(av["2022":]),yr(av["2022":])); return c,top
print(); show(E,"live list, held hedge"); c,top=show(F,"delisted added, held hedge"); c.rename("ret").rename_axis("date").to_csv(D.parent/"returns_venue_fade_corrected.csv")
top.rename("ret").rename_axis("date").to_csv(D.parent/"returns_venue_fade_top20.csv")
c2,_,_,_=roll(F,mult=2.); print("corrected 2x cost",st(c2)); print("corrected without 2025",st(c[c.index.year!=2025]))
mk=np.nan_to_num(C.B[:,1]); V.hedge=lambda i,H: np.concatenate([[1],np.cumprod(1+mk[i:i+H])])
show(E,"live list, index hedge"); show(F,"delisted added, index hedge")
