import re, pandas as pd, panel
from pathlib import Path
D=panel.D
for l in open(D/"dead.log"):
    m=re.match(r"\d+ \d+ (\S+) \d+ days",l)
    if m:
        f=D/"sp_gs"/f"{m[1]}.parquet"; d=pd.read_parquet(f); r=d.quote_volume.median()
        d["quote_volume"]=d.quote_volume*d.close; d.to_parquet(f); print(m[1],"%.0f"%d.quote_volume.median(),end="; ")
panel.put("gs",{f.stem:pd.read_parquet(f) for f in sorted((D/"sp_gs").glob("*.parquet"))},{})
