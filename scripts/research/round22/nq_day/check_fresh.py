"""Are the big fresh nights real? Contract change and overnight moves of 11 to 22 December 2026, NQ, ES against RTY and DOW."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D
from nb import P
for t in ("NQ","ES","RTY","DOW"):
    f=D/f"grid_{t}_fresh.npz"; g=G(t,"2026-12-01",path=f if f.exists() else None); p=P(g)
    last=pd.DataFrame(g.close).ffill(axis=1).iloc[:,-1].to_numpy(); first=pd.DataFrame(g.open).bfill(axis=1).iloc[:,0].to_numpy()
    j=np.r_[0,first[1:]/last[:-1]-1]; e=np.r_[np.nan,p.fill[:-1,78]]
    T=pd.DataFrame(dict(c16=np.r_[np.nan,p.fill[:-1,78]],o930=p.O,jump=j*1e4,roll=(p.roll-1)*1e4,night=(p.O/(e*p.roll)-1)*1e4,late60=np.r_[np.nan,(p.x[:,-1]/p.x[:,65]-1)[:-1]]*1e4),p.days)["2026-12-11":]
    print(t); print(T.round(1).to_string(header=t=="NQ"))
