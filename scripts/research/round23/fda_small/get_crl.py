"""openFDA's published complete response letters -> data/crl_fda.parquet. Before 2024 only letters of drugs that were approved later are published, so this list checks the 8-K search; it is not the event list."""
import sys, json, re, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20")); from net import get
r = json.loads(get("https://api.fda.gov/transparency/crl.json?limit=1000", H / "data/crl.json").read_bytes())["results"]
t = pd.DataFrame([dict(d=x.get("letter_date"), co=x.get("company_name"), app=str(x.get("application_number")), st=x.get("approval_status"), typ=x.get("letter_type")) for x in r]); t["d"] = pd.to_datetime(t.d, errors="coerce"); t.to_parquet(H / "data/crl_fda.parquet"); print(len(t), t.st.value_counts().to_dict(), t.typ.value_counts().to_dict(), t.groupby(t.d.dt.year).size().to_dict())
