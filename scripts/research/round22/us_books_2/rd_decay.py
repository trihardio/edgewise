"""Report Day: what is left to the close from each entry time, score z over .95, reports that could be bought in time."""
from us import *
t=pd.read_parquet(D/"rd_min.parquet").drop_duplicates("a"); t=t[t.pre&(t.hs<.005)&(t.mc>=5e8)&(t.z>.95)&(yr[t.i.values]>=2014)]; e=pd.read_parquet(D/"rd_eve.parquet"); e=e[(e.hs<.005)&(e.mc>=5e8)&(e.z>.95)&e["last"].notna()&(yr[e.i.values]>=2014)]
for x,cs in ((e,("b5","b15","b30","b60")),(t,("op","k31","k35","k45","k60"))):
    for c in cs: r=(x.c/x[c]-1).clip(-.5,.5).dropna(); d=r.groupby(x.i[r.index]).mean(); print(c,"n",len(r),"to the close %",round(100*r.mean(),2),"up %",round(100*(r>0).mean()),"t",round(d.mean()/d.std()*len(d)**.5,1))
