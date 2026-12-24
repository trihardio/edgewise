"""Reviewer's own download: USDA tables grouped on the server, and Yahoo prices."""
import sys, io, time, urllib.parse, os, certifi
from pathlib import Path
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
H=Path(__file__).parent; D=H/"data"; sys.path.insert(0,str(H.parents[1]/"round20"))
import pandas as pd; from net import get
def soc(i,sel,grp,name):
    f=D/name
    if f.exists(): return
    out=[];k=0
    while True:
        q={"$select":sel,"$limit":50000,"$offset":k*50000,"$order":grp or ":id"}
        if grp: q["$group"]=grp
        d=pd.read_csv(io.BytesIO(get(f"https://agtransport.usda.gov/resource/{i}.csv?"+urllib.parse.urlencode(q),timeout=180)),low_memory=False); time.sleep(1.2)
        out.append(d);k+=1
        if len(d)<50000: break
    d=pd.concat(out); d["date"]=pd.to_datetime(d["date"]); d.to_parquet(f); print(name,d.shape,d.date.min(),d.date.max(),flush=True)
soc("sruw-w49i","date,grain,class,destination,sum(mt) as mt","date,grain,class,destination","insp.parquet")
soc("wnn7-29tu","date,commodity,country,wkexportscmy,netsalescmy,outsalescmy,netsalesnmy,outsalesnmy",None,"esr.parquet")
import yfinance as yf
T="CF MOS NTR IPI ICL UAN LXU SQM DE AGCO CNH TITN LNN FMC SMG AVD CTVA SPY POT TRA AGU MON SYT ZC=F ZS=F ZW=F KE=F ZM=F ZL=F ^IRX CORN SOYB WEAT".split()
if not (D/"yf.parquet").exists():
    d=yf.download(T,start="1994-01-01",auto_adjust=False,progress=False,threads=False)
    d.columns=["|".join(c) for c in d.columns]; d.to_parquet(D/"yf.parquet"); print(d.shape,d.filter(like="Adj").notna().sum().to_dict())
