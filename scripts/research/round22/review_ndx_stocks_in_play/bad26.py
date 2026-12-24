import duckdb
from pathlib import Path
R=Path(__file__).resolve().parents[2]; Y=R/'round19/us_factory/data/yh.parquet'
c=duckdb.connect(); c.execute("set memory_limit='800MB'")
c.execute(f"""create table a as select sym,d,o,h,l,c,v,lag(c) over w pc,avg(c*v) over (partition by sym order by d rows between 20 preceding and 1 preceding) adv
 from '{Y}' where d>='2025-06-01' window w as (partition by sym order by d)""")
B="(o>h*1.0001 or o<l*0.9999)"
print('by month',c.sql(f"select strftime(d,'%Y-%m') m,count(*) n,sum(({B})::int) bad,sum(({B} and adv>5e7)::int) bad50, sum((adv>5e7)::int) n50 from a where d>='2025-10-01' group by 1 order by 1").fetchall())
print('worst days',c.sql(f"select d,sum(({B})::int) bad,count(*) n from a where d>='2026-01-01' group by 1 order by 2 desc limit 12").fetchall())
print('examples',c.sql(f"select sym,d,o,h,l,c,pc,v from a where {B} and adv>5e7 and d>='2026-01-01' order by random() limit 12").fetchall())
print('off',c.sql(f"select quantile_cont(greatest(o/h-1,l/o-1),[0.1,0.5,0.9,0.99])  from a where {B} and d>='2026-01-01'").fetchall())
