import duckdb, numpy as np, pandas as pd, os
from pathlib import Path
B=Path(__file__).resolve().parents[2]
d=B/"round22/ndx_earnings/data"; s=B/"round22/ndx_stocks_in_play/data"; r=B/"round22/review_ndx_stocks_in_play/data"
q=duckdb.sql; pd.set_option("display.width",220)
def sch(p):
    try: print(p.name, q(f"select count(*) from '{p}'").fetchone(), q(f"describe select * from '{p}'").df()[['column_name','column_type']].values.tolist())
    except Exception as e: print(p, str(e)[:100])
for p in ("auction","auction2","auction4"): sch(s/f"{p}.parquet")
for k in ("auction3","auction5"): f=sorted(os.listdir(s/k)); print(k,len(f),f[:3]); sch(s/k/f[0])
f=sorted(os.listdir(r)); print(len(f), f[:12], f[-12:])
u=B/"round19/us_factory/data"; z=np.load(u/"meta.npz",allow_pickle=True); days=z["days"]; ciks=z["ciks"]
k8=q(f"select * from '{B}/round20/us_text/data/k8.parquet' where items like '%2.02%'").df(); print(len(k8), k8.j.max(), k8.k.max(), k8.et.dt.year.value_counts().sort_index().to_dict(), k8.am.mean())
for i in k8.sample(3,random_state=1).itertuples(): print(i.j, i.et, i.fd, i.k, days[i.k] if i.k<len(days) else None, z["YS"][i.j] if i.j<len(ciks) else None, i.an)
for m in ("2013-01","2016-02","2020-07","2024-08","2026-01"):
    print(m, q(f"select count(distinct s) n, count(distinct (s,t)) sd, sum((k=570)::int) k570, sum((k=569)::int) k569, sum((k=571)::int) k571, sum((k=960)::int) k960, sum((k=959)::int) k959, sum((k<570 and k>0)::int) pre, sum((s='QQQ')::int) qqq, min(k), max(k), min(t), max(t), avg((volume is null)::int) nov, avg((close=open)::int) same from '{d}/min3/{m}.parquet'").df().round(2).to_dict("records")[0])
print(q(f"select t, count(distinct s) from '{d}/min3/2024-08.parquet' group by 1 order by 1 limit 6").fetchall())
print(q(f"select k,open from '{d}/min3/2024-08.parquet' where s='QQQ' and t=(select min(t) from '{d}/min3/2024-08.parquet' where s='QQQ') order by k limit 20").fetchall())
