import pandas as pd, numpy as np
from pathlib import Path
O=Path(__file__).resolve().parents[1]/"data/gx_crypto"; r=[]
for f in sorted(O.glob("*.parquet")):
    x=pd.read_parquet(f)
    if "mark_price" not in x: r.append((f.stem,len(x),0)+(np.nan,)*6); continue
    b=x[(x["sum"]>0)&x.mark_price.gt(0)] if "sum" in x else x[:0]
    if len(b)<30: r.append((f.stem,len(x),len(b))+(np.nan,)*6); continue
    e=np.log(b.mark_price/b.c); e0=np.log(b.mark_price/b.o); mult=(x.open_interest_usd/(x.open_interest*x.mark_price)).replace([np.inf,0],np.nan).median()
    v=(b.long_taker_size+b.short_taker_size)*mult*b.mark_price; r.append((f.stem,len(x),len(b),e.abs().median(),e0.abs().median(),e.abs().quantile(.99),(v/b["sum"]).median(),(v/b["sum"]).quantile(.05),(v/b["sum"]).quantile(.95)))
d=pd.DataFrame(r,columns="coin rows both dclose dopen dclose99 vratio v05 v95".split()); print(list(x.columns)); print(d.to_string() if len(d)<12 else d.describe().round(4).to_string()); print("no overlap", d[d.both<30].shape[0])
