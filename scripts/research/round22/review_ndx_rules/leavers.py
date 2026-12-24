"""Step 1 (written before opening the lab's code): Nasdaq-100 change table from Wikipedia, every leaver with its reason."""
import pandas as pd, re, io
from pathlib import Path
D=Path(__file__).parent/"data"
def table():
    t=pd.read_html(io.StringIO((D/"wiki.html").read_text(encoding="utf8")),match="Ticker")
    t=max(t,key=len); t.columns="date add add_name rem rem_name why".split()
    t["date"]=pd.to_datetime(t.date.str.replace(r"\[.*","",regex=True).str.strip(),format="%B %d, %Y",errors="coerce")
    return t[t.date.notna()].reset_index(drop=True)
if __name__=="__main__":
    t=table(); t.to_csv(D/"changes.csv",index=False); print(len(t),t.date.min(),t.date.max())
    x=t[(t.date>="2012-01-01")&t.rem.notna()&~((t.date.dt.month==12)&(t.date.dt.day>=15))]
    for r in x.itertuples(): print(r.date.date(),r.rem,"|",r.rem_name,"|",r.add,"|",re.sub(r"\[.*?\]","",str(r.why))[:150])
