"""Five more dead members, by cusip, for which a Yahoo ticker now belongs to another company."""
from ftd import *
c.execute(f"select f.sym sy, f.cusip cu, f.s::date::timestamp s, median(f.p)::double p from '{O}/ftd.parquet' f where f.cusip in ('075896100','92719A106','372917104','50076Q106','752344309') group by 1,2,3 order by 1,3").df().to_parquet(D / "data/src_ftd2.parquet")
