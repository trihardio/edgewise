import pandas as pd
R = pd.read_parquet("scripts/research/round21/review_more_venues/data/R.parquet")
for a in ("2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01", "2026-12-23"):
    p = R["2024-04-01":pd.Timestamp(a) - pd.Timedelta(days=2)]; print(a, (p.mean() / p.std() * 365 ** .5).round(2).nlargest(4).to_dict())
