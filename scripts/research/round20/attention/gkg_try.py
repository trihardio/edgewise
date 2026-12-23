import sys; sys.dont_write_bytecode = True
import time
from ch import q
for s in ("select min(date) a, max(date) b, count() n from datasets.gdelt_gkg", "select count() n, countIf(v1_organizations!='') o, uniq(source_common_name) s from datasets.gdelt_gkg where date>='2022-03-01' and date<'2022-03-08'"): t = time.time(); print(q(s).to_string(), round(time.time() - t), "s", flush=True)
