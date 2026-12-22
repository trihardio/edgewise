"""Explain the gap to the lab: same events and order, hedge as an hourly rebalanced index instead of a held basket."""
import venue as V, cascade as C
from venue import *
E=events(); v=pd.read_csv(R/"scripts/research/round19/events/data/venue_first.csv").reset_index(); o={(a[0].upper(),c):i for i,a,c in v[["index","venue","coin"]].itertuples(index=False)}
E["qv"]=[-o[(a,base(s))] for a,s in zip(E.ven,E.sym)]; E=E.sort_values(["i","qv"],ascending=[True,False])
PK={2022:("U",3,True,False,False),2023:("U",3,True,False,False),2024:("U",3,True,False,False),2025:("UBC",30,True,True,False),2026:("UBC",14,True,True,False)}
def ch(): return pd.concat([book(E,g[1],g[2],g[3],g[4],g[0])[0][str(y)] for y,g in PK.items()])
x=ch(); print("held basket",st(x),yr(x)); mk=np.nan_to_num(C.B[:,1]); V.hedge=lambda i,H: np.concatenate([[1],np.cumprod(1+mk[i:i+H])]); x=ch(); print("rebalanced index",st(x),yr(x))
L=pd.read_csv(R/"scripts/research/round19/events/returns_venue_listing_fade.csv",parse_dates=["date"]).set_index("date").ret; print("daily corr with lab",round(x.corr(L),3))
