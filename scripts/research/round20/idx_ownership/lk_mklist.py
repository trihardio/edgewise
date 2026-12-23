"""List of ownership filings still to fetch (liquid stocks only), older ones first."""
import csv, lk_get
from lk_get import D
d = lk_get.table(); q = d[(d.val >= 1e9) & d.url.notna()].copy(); q["out"] = [D / "pdf" / u.split("?")[0].split("/")[-1].replace(".pdf-0", ".pdf") for u in q.url]; q = q[[not o.exists() for o in q.out]].drop_duplicates("out")
q["new"] = q.name.fillna("").str.startswith("LK-"); q["y"] = q.t.dt.year; q = q.sort_values(["new", "t"]); q[["url", "out"]].to_csv(D / "todo.csv", index=False); print(len(q), q.groupby("y").size().to_dict(), q.new.sum())
