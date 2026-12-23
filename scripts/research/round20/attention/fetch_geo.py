"""GDELT events by country and day of first publication (date_added): mentions, share of conflict, tone, Goldstein. One row per country and day (UTC)."""
import sys; sys.dont_write_bytecode = True
import time
from pathlib import Path
import pandas as pd
from ch import q
ME = Path(__file__).parent; D = ME / "data/geo"; D.mkdir(exist_ok=True)
C = "US CA MX BR AR CI PE CO UK GM FR IT SP SW SZ NL BE AU EI NO DA FI PL GR TU RS IS SF EG SA QA AE KU IN PK CH HK TW KS JA SN MY TH ID RP VM AS NZ NI KE".split()
for y in range(2015, 2027):
    f = D / f"{y}.parquet"
    if f.exists(): continue
    t0 = time.time(); L = ",".join(f"'{c}'" for c in C)
    d = q(f"""select action_geo_country_code c, toDate(date_added) d, count() n, sum(num_mentions) m, toFloat32(avg(avg_tone)) tone, toFloat32(avg(goldstein_scale)) gold, countIf(quad_class=4) mc, countIf(quad_class=3) vc, countIf(event_root_code='14') prot,
 toFloat32(sumIf(avg_tone, actor1_type1_code='BUS' or actor2_type1_code='BUS')) tbus, countIf(actor1_type1_code='BUS' or actor2_type1_code='BUS') nbus
 from datasets.gdelt_events where day>='{y - 1}-12-01' and day<'{y + 1}-01-02' and date_added>='{y}-01-01 00:00:00' and date_added<'{y + 1}-01-01 00:00:00' and c in ({L}) group by c, d order by c, d""")
    d.to_parquet(f); print(y, len(d), d.d.nunique(), round(d.attrs.get("mb", 0), 1), "MB", round(time.time() - t0), "s", flush=True)
a = pd.concat([pd.read_parquet(D / f"{y}.parquet") for y in range(2015, 2027)]); a["d"] = pd.to_datetime(a.d); a.to_parquet(ME / "data/geo.parquet"); print("done", len(a))
