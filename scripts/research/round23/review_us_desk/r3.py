"""After opening the lab's code: which part explains the gap? Hedge form by year, the 'no results release found' rows, the score."""
from desk import *
L=pd.read_csv(H.parent/"us_desk/returns_us_desk_without_engine.csv"); lab=pd.Series(L.iloc[:,1].values,pd.to_datetime(L.iloc[:,0]).values.astype("datetime64[D]")).reindex(days).fillna(0).values
F={w:flag(w) for w in (0,21,63,126)}; fm=lambda y:np.where(y<2020,63,np.where(y<2026,126,0))
def mk(by): o=np.zeros(T); [o.__setitem__(t,F[by(yr[t+1])][t]) for t in range(T-1)]; return o
HL=mk(lambda y:63 if y<2020 else 126 if y<2026 else 0); HL[yr<2016]=0
z=np.load(H.parent/"us_desk/data/final.npz",allow_pickle=True); print({k:z[k].shape for k in z.files})
for none in (False,True) if __name__=='__main__' else ():
    fd=fdlots(none); rd=E_[E_.rd&fresh(E_.age,none)].copy(); rd["w"]=rdw(rd); se=E_[E_.se&fresh(E_.age,none)].copy(); se["w"]=rdw(se)
    for n,h in (("as described 21/63",HEDGE),("lab code 63/126",HL),("always",np.ones(T)),("none",np.zeros(T))): st(f"{none} FD hedge {n}",run(fd,hedge=h))
    a=run(fd,rd,se,hedge=HL); st(f"{none} desk, lab hedge",a); print("   corr with lab",np.corrcoef(a[yr>=2016],lab[yr>=2016])[0,1].round(3))
