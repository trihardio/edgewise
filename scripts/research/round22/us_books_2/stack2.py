"""What should sit on fresh Filing Drift's free cash: Report Day, Report Week or both? Capped so that nothing goes over 1x."""
from us import *
r=lambda f: pd.read_csv(ME/f"returns_{f}.csv").ret.values
d0=pd.read_csv(ME/"returns_filing_drift_fresh_hedged.csv").date.astype(str).to_numpy("U10").astype("datetime64[D]"); pos=np.searchsorted(days,d0); h=np.zeros(T); h[pos]=r("filing_drift_fresh_hedged"); q=np.load(D/"rd_all_long_20.npz"); inv=np.load(D/"fresh_inv.npy"); rows=[]
A={"Report Day":(q["r"],q["w"])}
for z in ("all","2bn+"): x=np.load(D/f"rw_{z}_20.npz"); A[f"Report Week {z}"]=(x["r"],x["w"])
m=yr>=2016; print("daily correlation over bills:",{k:np.corrcoef((a-TB)[m],(h-TB)[m])[0,1].round(2) for k,(a,_) in A.items()},"Report Day with Week",np.corrcoef(A["Report Day"][0][m],A["Report Week all"][0][m])[0,1].round(2)); show("fresh hedged",h)
for nm,(a,w) in A.items():
    f=np.minimum(1,np.maximum(1-inv,0)/np.maximum(w,1e-9)); x=h+np.where(w>0,(a-TB)*f,a-TB); s=show(f"+ {nm}",x); print("     ",dl(x,h)); rows.append(["stack",nm,s["cagr"],s["sh"],""])
    if nm=="Report Week all": save("report_week_hedged",a)
trial(rows)
