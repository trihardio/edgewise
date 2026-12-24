"""Treasury note and bond auctions (dates, announcement dates, sizes) from fiscaldata.treasury.gov, which publishes no robots.txt limit."""
import json, time, urllib.request, pandas as pd
from pathlib import Path
B = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?fields=auction_date,announcemt_date,issue_date,security_type,security_term,reopening,inflation_index_security,offering_amt,bid_to_cover_ratio,high_yield&filter=security_type:in:(Note,Bond),auction_date:gte:1980-01-01&page[size]=2000&page[number]="
rows, p = [], 1
while True:
    q = urllib.request.Request((B + str(p)).replace("[", "%5B").replace("]", "%5D"), headers={"User-Agent": "paper-research-reader"}); d = json.load(urllib.request.urlopen(q, timeout=60)); rows += d["data"]
    if p >= d["meta"]["total-pages"]: break
    p += 1; time.sleep(2)
d = pd.DataFrame(rows); d.to_parquet(Path(__file__).parent / "data/auctions.parquet"); print(d.shape, d.auction_date.min(), d.auction_date.max()); print(d.groupby("security_term").auction_date.agg(["size", "min", "max"]).sort_values("size").tail(14).to_string())
