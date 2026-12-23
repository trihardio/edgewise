"""US Congress share disclosures (ZipLime/congress-trading on Hugging Face, CC0, rebuilt daily): trades, members, committees."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1])); from net import get
D = Path(__file__).parent / "data/cong"
for f in ("trades/trades-house", "trades/trades-senate", "reference/legislators", "reference/committee_members", "reference/committees", "reference/legislator_terms"):
    p = get(f"https://huggingface.co/datasets/ZipLime/congress-trading/resolve/main/data/{f}.parquet", D / (f.split("/")[1] + ".parquet")); print(p.name, p.stat().st_size)
import pandas as pd
t = pd.concat([pd.read_parquet(D / "trades-house.parquet"), pd.read_parquet(D / "trades-senate.parquet")], ignore_index=True); t.to_parquet(D / "all.parquet"); print(t.dtypes.to_string()); print(t.source_form.value_counts().to_dict()); q = t[(t.source_form == "ptr") & t.superseded_by.isna()]
print(q.groupby([pd.to_datetime(q.filing_date).dt.year, "chamber"]).size().unstack().to_string()); print(q.transaction_type.value_counts().to_dict(), q.asset_category.value_counts().to_dict())
