"""Pull what is needed out of the big defeatbeta tables: WBA's bars, and month-end market values of every US name above 4bn."""
import duckdb, pandas as pd
from pathlib import Path
D=Path(__file__).parent/"data"; U=Path(__file__).parents[2]/"round19/us_factory/data/defeatbeta/data/US"
c=duckdb.connect(); c.sql("set memory_limit='700MB'"); c.sql("set threads=2"); c.sql(f"set temp_directory='{D}/tmp'")
w=c.sql(f"select report_date,open,close,volume from '{U}/stock_prices.parquet' where symbol='WBA' and report_date>='2010-06-01' order by 1").df(); w.index=pd.to_datetime(w.pop("report_date"))
v=c.sql(f"select * from '{U}/stock_dividend_events.parquet' where symbol='WBA' and report_date>='2024-07-01'").df(); print(v.to_string())
f=pd.Series(1.0,w.index); amt=[k for k in v.columns if k not in("symbol","report_date")][0]
for r in v.itertuples(): f[w.index<pd.Timestamp(r.report_date)]*=1-float(getattr(r,amt))/w.close[:pd.Timestamp(r.report_date)].iloc[-2]
w["adj_close"]=w.close*f; w.to_parquet(D/"px"/"DB_WBA.parquet")
c.sql(f"""create table p as select symbol, date_trunc('month',cast(report_date as date)) m, max(cast(report_date as date)) d, arg_max(close,report_date) c, sum(close*volume)/count(*)*252 dv from '{U}/stock_prices.parquet' where report_date>='2011-12-01' group by 1,2""")
c.sql(f"""create table s as select symbol, cast(report_date as date) d, shares_outstanding n from '{U}/stock_shares_outstanding.parquet'""")
r=c.sql(f"select p.symbol,p.d,p.c,s.n,s.d sd,p.c*s.n mc,p.dv dv,f.f0 from p asof join s on p.symbol=s.symbol and p.d>=s.d join (select symbol, min(cast(report_date as date)) f0 from read_parquet('{U}/stock_prices.parquet') group by 1) f on f.symbol=p.symbol where p.c*s.n>4e9").df()
i=c.sql(f"select symbol,sector,industry,country from '{U}/stock_profile.parquet'").df(); r=r.merge(i,on="symbol",how="left"); r.to_parquet(D/"mcap.parquet"); print(len(r),r.symbol.nunique(),r.d.min(),r.d.max())
