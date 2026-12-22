"""January picks of the venue fade: lab procedure, delisted Upbit coins added, BOB out, held hedge, December added."""
from venue import *
M={'IP':'2025-08-08','OMNI':'2025-07-29','RVN':'2025-06-05','SOPH':'2025-05-28','OM':'2025-05-21','BONK':'2024-11-20','DRIFT':'2024-11-08','UXLINK':'2024-09-03','GAL':'2024-07-11','STG':'2024-05-30','BLUR':'2023-06-27'}
def full(shift=0, skip=(("bithumb","BOB"),)):
    E=events(shift=shift,skip=skip); add=[]
    for c,d in M.items():
        for s in B2S.get(c,[]):
            i=T0.searchsorted(pd.Timestamp(d)+pd.Timedelta(days=2))+shift; j=J[s]
            if not np.isfinite(op[i,j]) or i-first[j]<504 or np.nansum(np.asarray(qv[i-72:i,j]))<3e6: continue
            add.append((i,"U",s,j,float(cl[i-1,j]/op[i-72,j]-1),np.nansum(np.asarray(qv[i-72:i,j]))))
    return pd.concat([E,pd.DataFrame(add,columns=E.columns)]).sort_values(["i","qv"],ascending=[True,False]).reset_index(drop=True)
if __name__=="__main__":
    F=full(); F.to_pickle(D/"events_full.pkl"); c,pk,tr,G=roll(F); print("events",len(F)); print("picks",pk); print("chain",st(c),yr(c))
    c0,p0,_,_=roll(full(skip=())); print("with BOB",p0,st(c0[:"2026-11-30"]))
    for e,n in (("2026-11-30","to Nov 30"),("2026-12-21","to Dec 21")):
        s=pd.Series({g:x[0][:e].mean()/x[0][:e].std()*365**.5 for g,x in G.items()}).sort_values(ascending=False); print(n); print(s.head(6).round(3).to_string())
    s=pd.Series({g:x[0][:"2025"].mean()/x[0][:"2025"].std()*365**.5 for g,x in G.items()}).sort_values(ascending=False); print("January 2026"); print(s.head(4).round(3).to_string())
    A=("UBC",14,True,True,False); B=("UBC",7,True,True,False)
    for g in (A,B): x=G[g][0]; print(g,"2022+",st(x["2022":]),yr(x["2022":]),"Dec",round(100*((1+x["2026-12"]).prod()-1),2))
    for sh in (0,1,3,6,12,24):
        E=full(sh); print("late",sh,"h",*[(st(book(E,g[1],g[2],g[3],g[4],g[0])[0]["2022":])) for g in (A,B)])
