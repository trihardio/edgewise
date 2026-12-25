"""openFDA's whole drugsfda file -> data/appr.parquet: every approval of an NDA/BLA (first approval and efficacy supplements) with its brand and ingredient names."""
import sys, json, zipfile, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20")); from net import get
z = zipfile.ZipFile(get("https://download.open.fda.gov/drug/drugsfda/drug-drugsfda-0001-of-0001.json.zip", H / "data/drugsfda.zip")); x = json.load(z.open(z.namelist()[0]))["results"]; r = []
for a in x:
    n = a["application_number"]
    if n[:3] not in ("NDA", "BLA"): continue
    br = sorted({p.get("brand_name", "") for p in a.get("products", [])} - {""}); ing = sorted({i.get("name", "") for p in a.get("products", []) for i in p.get("active_ingredients", [])} - {""})
    for s in a.get("submissions", []):
        d = s.get("submission_status_date", ""); c = s.get("submission_class_code_description", "")
        if s.get("submission_status") == "AP" and d >= "2010" and (s["submission_type"] == "ORIG" or c == "Efficacy"): r.append((n, s["submission_type"], d, c, s.get("review_priority", ""), a.get("sponsor_name", ""), "|".join(br), "|".join(ing)))
t = pd.DataFrame(r, columns="app typ d cls pri sp brand ing".split()).drop_duplicates(); t["d"] = pd.to_datetime(t.d); t.to_parquet(H / "data/appr.parquet"); print(len(t), t.typ.value_counts().to_dict(), t[t.typ == "ORIG"].groupby(t.d.dt.year).size().to_dict(), (t.brand == "").sum())
