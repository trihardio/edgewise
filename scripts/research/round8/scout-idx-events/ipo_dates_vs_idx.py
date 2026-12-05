"""Scout round 8: compare Yahoo's first daily bar with the exchange's own listing date for every current IDX stock listed 2018-01-01 or later.
Source: www.idx.id /primary/StockData/GetSecuritiesStock (named client, plain GET, one request). Prints counts only (2018+ listings)."""
import json, time
import pandas as pd, requests
from pathlib import Path
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-events"
r = requests.get("https://www.idx.id/primary/StockData/GetSecuritiesStock?start=0&length=9999&code=&sector=&board=&language=id-id", headers={"User-Agent": "Edgewise"}, timeout=60)
j = r.json(); rows = j.get("data", [])
print("HTTP", r.status_code, "rows", len(rows), "keys", list(rows[0].keys())[:10])
d = pd.DataFrame(rows)
col = next(c for c in d.columns if "list" in c.lower() and "date" in c.lower() or c.lower() in ("tanggalpencatatan", "listingdate"))
code = next(c for c in d.columns if c.lower() in ("code", "kode", "kodeemiten"))
d["listing"] = pd.to_datetime(d[col].astype(str).str[:10], errors="coerce")
d = d[d.listing >= pd.Timestamp("2018-01-01")][[code, "listing"]].rename(columns={code: "sym"})
print("IDX current stocks with listing date >= 2018:", len(d), "per year:", d.groupby(d.listing.dt.year).size().to_dict())
y = pd.read_csv(OUT / "yahoo_first_bar_listings_2018plus.csv", parse_dates=["first"])
m = y.merge(d, on="sym", how="inner"); m["diff"] = (m["first"] - m["listing"]).dt.days
print("matched symbols:", len(m), "| first bar == listing date:", int((m["diff"] == 0).sum()), "| within 3 days:", int((m["diff"].abs() <= 3).sum()),
      "| later by >3 days:", int((m["diff"] > 3).sum()), "| earlier by >3 days:", int((m["diff"] < -3).sum()))
print("IDX >=2018 listings missing from the Yahoo cache:", len(set(d.sym) - set(y.sym)), "| Yahoo >=2018 first bars with no IDX listing date >=2018:", len(set(y.sym) - set(d.sym)))
print("diff>3 sample:", m[m["diff"].abs() > 3][["sym", "first", "listing", "diff"]].head(5).values.tolist())
m.to_csv(OUT / "yahoo_vs_idx_listing_dates_2018plus.csv", index=False)
