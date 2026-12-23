"""Step 1: the books, their dollar returns and the return to plan with."""
from mix import *
R = load(); R.to_parquet(H / "data/R.parquet"); T = plan_table(R); T.to_csv(H / "books.csv", float_format="%.4f")
x = T.copy(); x[["mean", "vol", "a", "b", "c", "plan"]] *= 100; print(x.round(dict(years=1, mean=1, vol=1, sr=2, a=1, b=1, c=1, plan=1, psr=2)).to_string())
