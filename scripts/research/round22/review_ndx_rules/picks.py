"""Clean the line: drop broken share counts by rule (a later reverse split leaves old counts unadjusted), list the symbols whose bars are needed."""
import pandas as pd
from line import *
SP=pd.read_parquet(RS/"round19/us_factory/data/defeatbeta/data/US/stock_split_events.parquet")
def factor(x):
    a,b=str(x).split(":") if ":" in str(x) else (x,1); return float(a)/float(b)
def clean():
    s=SP.copy(); s["f"]=s.split_factor.map(factor); s["d"]=pd.to_datetime(s.report_date); s=s[(s.f<.99)&(s.d>="2012-01-01")]; last=s.groupby("symbol").d.max(); last=last.drop([x for x in ("LCID","SIRI") if x in last])
    l=pd.read_parquet(D/"line.parquet"); l=l[~(l.symbol.map(last)>l.d)]; l=l[~l.symbol.isin(["CMCSA","CMCSK","GOOG","GOOGL","AVGO","LBTYB","LBTYK","LBTYA","FOX","FOXA","NWS","NWSA","DISCK","SIRI","VOD"])]
    l=l.sort_values(["me","mc"],ascending=[True,False]); return l
if __name__=="__main__":
    l=clean(); print("reverse splits kept out:",SP.split_factor.head(3).tolist()); a=l[~l.adr]; a=a.groupby("me").head(6); b=l.groupby("me").head(4); w=sorted(set(a.symbol)|set(b.symbol)); (D/"need.txt").write_text(" ".join(w)); print(len(w))
    for k,g in a[a.me>="2014-11"].groupby("me"): print(k[2:]," ".join(f"{s}{v/1e9:.0f}" for s,v in zip(g.symbol[:4],g.mc[:4])),end="|")
