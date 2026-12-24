import pandas as pd, re
from eng import LAB, D
L=[]
for f in sorted((LAB/"sg").glob("*.parquet")):
    d=pd.read_parquet(f,columns=["date","name","rem","cur","last","vol","bid","ask","mkt","open","high","low","value","code"]); d=d[~d.mkt.isin(["INDEX","GLOBALQUOTE","CLOB INTL"])&d["last"].gt(0)]
    d=d[~d.name.str.upper().str.contains(r"ETF|%|\bW\d{5,6}|\bCW\b|\bPW\b|ECW|EPW|DLC|\dXLONG|\dXSHORT|NCPS|\bPERP|\bBOND|T-BILL|NOTES|\bNTS\b|ISHARES|LYXOR|DBXT|XTRACK|\bGDR|\bADR|\bSDR|AMUNDI|UETF| R\d{5,6}|WARR|\bRTS|\bPREF|\bBILL|\bMTN|GB\d|\$|10TH|NCCPS|CPS\b|STRC|CERT|LONG ?\d|SHORT ?\d| ID X|S&P|MSCI")]
    for c in ("name","rem","cur","mkt","code"): d[c]=d[c].astype("category")
    for c in ("value","vol"): d[c]=d[c].astype("float32")
    L.append(d)
for c in ("name","rem","cur","mkt","code"):
    u=pd.api.types.union_categoricals([x[c] for x in L]).categories
    for x in L: x[c]=x[c].cat.set_categories(u)
d=pd.concat(L); d.to_parquet(D/"sg_raw.parquet"); print(d.shape,d.code.nunique(),d.date.min(),d.date.max())
print(d.groupby(d.date.astype(str).str[:4]).agg(n=("code","nunique"),days=("date","nunique"),bid0=("bid",lambda x:(~(x>0)).mean())).round(2).T.to_string())
n=d.groupby("code",observed=True).name.last().astype(str); print(n.sample(40,random_state=3).tolist())
