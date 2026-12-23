"""Auditor changes (8-K item 4.01), alone and near a late filing."""
from base import *
from ev2 import line
a = duckdb.sql(f"select cik, accession_no an, knowledge_date kd, is_amendment am from '{W}/auditor_events.parquet' where knowledge_date>='2010-06-01'").df(); a["j"] = a.cik.map(JX); a = a[a.j.notna()]; a["j"] = a.j.astype(int); a["k"] = next_session(a.kd); a = a.sort_values(["j", "k", "am"]).drop_duplicates(["j", "k"])
a["since"] = a.groupby("j").k.diff().fillna(9999); n = pd.read_parquet(W / "e_nt.parquet", columns=["j", "k"]); NK = {j: x.k.values for j, x in n.groupby("j")}
a["nt"] = [bool(((NK[j] <= k) & (NK[j] > k - 252)).any()) if j in NK else False for j, k in zip(a.j, a.k)]
e = features(a[["j", "k", "am", "since", "nt"]]); e.to_parquet(W / "e_aud.parquet"); e = e[(e.p >= 3) & (e.mc >= 1e8)]
for lab, q in (("all", e), ("first in a year", e[e.since > 252]), ("second in a year", e[(e.since <= 252) & (e.since > 5)]), ("amended", e[e.am]), ("after late filing", e[e.nt]), ("300m+", e[e.mc >= 3e8]), ("300m+ late", e[(e.mc >= 3e8) & e.nt]), ("300m+ again", e[(e.mc >= 3e8) & (e.since <= 252) & (e.since > 5)])): print(f"{lab:18s}", line(q)); print(" " * 12 + "IWM   ", line(q, "x"))
