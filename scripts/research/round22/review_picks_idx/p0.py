import numpy as np,pandas as pd
b='scripts/research/round22/idx_dead/data/mirror/new/scripts/research/'
z=np.load(b+'round20/review_idx_improve/data/panel.npz')
d=pd.DatetimeIndex(z['days']);R=z['R'];val=z['val'];src=z['src'];O=z['O'];C=z['C'];prev=z['prev'];H=z['H'];L=z['L']
v20=pd.DataFrame(val).rolling(20,min_periods=20).mean().to_numpy()
pool=np.isfinite(C)&(v20>=1e9)&(R>=60)
print('years: days pool/day, src share in pool 0..4, |open-prev|<1%, <0.1%, H==L')
for y in range(2005,2027):
    m=(d.year==y)[:,None]&pool
    s=src[m]; o=(O*R/C)[m]; p=prev[m]
    print(y,(d.year==y).sum(),round(m.sum()/(d.year==y).sum()), [round(float((s==k).mean()),2) for k in range(5)], round(float(np.mean(abs(o-p)<.01*p)),2), round(float(np.mean(abs(o-p)<1e-3*p)),2), round(float((H[m]==L[m]).mean()),3))
