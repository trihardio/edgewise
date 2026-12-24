"""Every row of a year with the filters that are known beforehand: price, volume, history; none on the traded move."""
import sys,pandas as pd
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ndx_stocks_in_play"))
import model2 as M
def every(y):
    x=pd.read_parquet(M.D/'panel.parquet',filters=[('d','>=',pd.Timestamp(y,1,1)),('d','<=',pd.Timestamp(y,12,31))]); x['xg']=x.gap-x.sgap; x['ga']=x.xg/x.atr; x['oc']=x.c/x.o-1-x.sday
    return x[(x.raw>=5)&(x.gap.abs()<3)&(x.n>60)&(x.adv>=5e7)&(x.atr>0)].reset_index(drop=True)
