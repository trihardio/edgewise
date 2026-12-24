"""My own Nasdaq-100 waiting line (before opening the lab's): month-end market value (defeatbeta close x shares, both split-adjusted),
listed on Nasdaq that day, outside the index, no financials / REITs / partnerships / depositary shares."""
import pandas as pd, numpy as np, re
from pathlib import Path
H=Path(__file__).parent; D=H/"data"; RS=H.parents[1]
MAP={"FB":"META","PCLN":"BKNG","QVCA":"QVCGA","QRTEA":"QVCGA","SYMC":"GEN","NLOK":"GEN","CTRP":"TCOM","MYL":"VTRS","WLTW":"WTW","DISCA":"WBD","VIAB":"PSKY","VIAC":"PSKY","FI":"FISV","KFT":"MDLZ","LMCA":"FWONA","LMCK":"FWONK","UAUA":"UAL"}
# first month-end on Nasdaq for companies that came from the NYSE (company news; only names that could be near the front of the line)
CAME={"TXN":"2012-01","MDLZ":"2012-06","VIAB":"2011-12","MAR":"2013-10","WBA":"2014-12","PEP":"2017-12","XEL":"2018-01","UAL":"2018-09","EXC":"2019-09","AEP":"2020-11","HON":"2021-05","KDP":"2020-09","AZN":"2020-09","LIN":"2023-10","BKR":"2021-12","PLTR":"2024-11","SHOP":"2025-03","TRI":"2025-02","WMT":"2025-12","KMB":"2025-11","DASH":"2023-09","ROP":"2023-01","CCEP":"2019-05","CSX":"2015-12","TMUS":"2015-10","PYPL":"2015-07","CEG":"2022-02","FER":"2024-05","EA":"2011-12","NXPI":"2010-08","AXON":"2001-01","AMD":"2015-01","SBUX":"2001-01","LCID":"2021-07","CRWV":"2025-03","WTW":"2016-01","AAL":"2013-12","GM":"2026-09","HLT":"2026-09","LUMN":"2099","APA":"2019-12","SNY":"2099","PCAR":"2001-01"}
FIN={"MSTR"}; 
def members():
    st=set(pd.read_csv(RS/"ndx_history/today.csv",comment="#").symbol); t=pd.read_csv(D/"changes.csv",parse_dates=["date"]).sort_values("date",ascending=False,kind="stable")
    sp=[]; cur=set(st); asof=pd.Timestamp("2026-11-24"); 
    for r in t[t.date>asof].itertuples(): cur|={r.add} if isinstance(r.add,str) else set(); cur-={r.rem}
    out=[(pd.Timestamp("2100-01-01"),set(cur))]
    for d,g in t.groupby("date",sort=False):
        a,b=set(g["add"].dropna()),set(g.rem.dropna()); cur=(cur-a)|b; out.append((d,set(cur)))   # members BEFORE d
    return out[::-1]
def member_on(M,d):
    s=next(m for e,m in M[:-1] if d<e) if d<M[-2][0] else M[-1][1]; return {MAP.get(x,x) for x in s}
def raw_line():
    m=pd.read_parquet(D/"mcap.parquet"); m["d"]=pd.to_datetime(m.d); m["me"]=m.d.dt.strftime("%Y-%m")
    l=pd.read_csv(RS/"round22/ndx_rules/data/nasdaqlisted.txt",sep="|").dropna(subset=["Symbol"]); l=l[l.ETF!="Y"].set_index("Symbol")["Security Name"]
    m=m[m.symbol.isin(l.index)].copy(); m["nm"]=m.symbol.map(l); m["adr"]=m.nm.str.contains("Depositary|ADS|ADR",regex=True); m["lp"]=m.nm.str.contains(r"L\.P\.|Partners|Limited Partnership|Units?\b|Warrant|Preferred|Notes")
    m["fin"]=(m.sector=="Financial Services")&~m.symbol.isin(FIN); m["reit"]=m.industry.fillna("").str.startswith("REIT")
    m=m[~m.lp&~m.fin&~m.reit&(m.dv>.25*m.mc)&((m.d-pd.to_datetime(m.f0)).dt.days>=75)]; m=m[[CAME.get(s,"1900")<=k for s,k in zip(m.symbol,m.me)]]
    return m
if __name__=="__main__":
    M=members(); print("members by year",{str(y):len(member_on(M,pd.Timestamp(f"{y}-06-29"))) for y in range(2012,2027)})
    m=raw_line(); L=[]
    for k,g in m.groupby("me"):
        d=g.d.max(); g=g[g.d>=d-pd.Timedelta(days=4)]; mem=member_on(M,d); g=g[~g.symbol.isin(mem)].sort_values("mc",ascending=False)
        print(k," ".join(f"{s}{'*' if a else ''}:{v/1e9:.0f}" for s,a,v in zip(g.symbol[:9],g.adr[:9],g.mc[:9])))
        L.append(g.assign(rk=range(1,len(g)+1)))
    pd.concat(L)[["me","d","symbol","nm","adr","mc","rk","n","sd","c"]].to_parquet(D/"line.parquet")
