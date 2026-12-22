import pandas as pd,numpy as np
from pm_book import *
def wk(path='data/pm_weekly.parquet'):
    r=pd.read_parquet(path)
    yes=r.p0>=.5; r['seen']=np.where(yes,r.p0,1-r.p0);r['fill']=np.where(yes,r.p1,1-r.p1);r['hit']=np.where(yes,r.win,1-r.win);r['side']=np.where(yes,'yes','no')
    r['t_in']=pd.to_datetime(r.tfill,unit='s',utc=True);r['t_out']=r.closed.where(r.closed.notna(),r.end);r['y']=r.t_in.dt.year;r['held']=(r.t_out-r.t_in).dt.total_seconds()/86400
    return r
if __name__=='__main__':
    r=wk()
    for sp in(False,True):
     for a,b in((0,3),(3,10),(10,20),(20,45),(45,120)):
      for lo,hi in((.6,.8),(.8,.9),(.9,.95),(.95,.98)):
        x=r[(r.sport==sp)&(r.H>=a)&(r.H<b)&(r.seen>=lo)&(r.seen<hi)&(r.fill>.05)&(r.fill<.985)];x=x.sample(frac=1,random_state=1).groupby('ev').head(1).sort_values('t_in')
        if len(x)>100: print('S' if sp else 'o',a,b,lo,line(x,roi(x)),'held',round(x.held.median()))
