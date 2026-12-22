# the lab's engine.py: cut the data at a date and compare the last weights with the full run
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../us_leverage')
from engine import weights,U,EQ
from ens import P,ibs,MAP
import pandas as pd
r=P[U]; b=pd.DataFrame({u:ibs(MAP[u][0]) for u in EQ}); f=weights(r,b,P['cash'])
for d in('2005-03-15','2008-10-10','2013-06-21','2018-02-06','2020-03-17','2025-04-09'): print(d,float((weights(r[:d],b[:d],P['cash'][:d]).iloc[-1]-f.loc[d]).abs().max()))
