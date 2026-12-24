"""What does a short of the Russell 2000 really cost? ProShares short funds hold it through swaps at the banks' rate, so their own daily NAV shows it:
fund = -L x index + (1+L) x bill - L x s - fee, so s = [(1+L) x bill - fee - fund - L x index] / L. Distribution days (NAV falls by the payout) are removed by a robust daily mean.
-> data/borrow.csv: spread a year by fund and year; SH / SDS on SPY as the check of the method."""
from us import *
n=pd.read_parquet(RR/"round21/etf_flows/data/nav.parquet"); n["d"]=n.d.values.astype("datetime64[D]"); ix={"RWM":(1,IWM,.0095),"TWM":(2,IWM,.0095),"SRTY":(3,IWM,.0095),"SH":(1,SPY,.0089),"SDS":(2,SPY,.0090),"SPXU":(3,SPY,.0090)}; out={}
gap=np.r_[1,np.diff(days).astype(int)]; bill=TB
for s,(L,idx,fee) in ix.items():
    x=n[n.s==s].drop_duplicates("d").set_index("d").nav.reindex(days).values; f=np.r_[np.nan,x[1:]/x[:-1]-1]; res=f+L*idx-(1+L)*bill+fee*gap/365; o={}
    for y in range(2010,2027):
        m=(yr==y)&np.isfinite(res); r=res[m]; med=np.median(r); sd=1.4826*np.median(np.abs(r-med)); k=r-med>-6*sd-4e-4; o[y]=-(r[k&(r-med<6*sd+4e-4)]).mean()*252/L*100
    out[s]=o
t=pd.DataFrame(out).round(2); print(t.T.to_string()); t.to_csv(D/"borrow.csv")
