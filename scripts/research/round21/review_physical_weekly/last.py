from core import *
for f in ("insp","esr"): d=pd.read_parquet(D/f"{f}.parquet",columns=["date"]).date; print(f,d.min().date(),d.max().date(),len(d))
c=pd.read_csv(H/"returns_farm_suppliers_corrected.csv",parse_dates=["date"]).set_index("date").ret; print(st(c)[0],len(c),c.index[0],c.index[-1],"nan",c.isna().sum(),"dup",c.index.duplicated().sum(),"since 15 Jul 2025",round(100*((1+c["2025-07-15":]).prod()-1),1))
g=pd.read_csv(D/"mine_grain_fixed.csv",parse_dates=["date"]).set_index("date").ret; l=pd.read_csv(H.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret
s=lambda y:round(float(y.mean()/y.std()*ANN),2); print("my grain without 2010, 2020",s(g[~g.index.year.isin([2010,2020])]),"corr corrected farm vs grain",round(c.corr(l),2)); j=pd.concat([c,l],axis=1).fillna(0)["2000":]; print("three quarters of each",st(.75*j.sum(axis=1))[0])
