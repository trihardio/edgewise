import pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"; p = pd.read_csv(D / "prod_rank.csv"); t = set(pd.read_csv(D / "map_us_top.csv").j) | set(pd.concat([pd.read_parquet(f, columns=["id"]) for f in (D / "wiki_us").glob("*.parquet")]).id.astype(int)); p = p[(p.rk <= 15) & p.j.isin(t)]
x = p[["path"]].drop_duplicates().sort_values("path"); pd.DataFrame(dict(id=x.path, title=x.path)).to_csv(D / "map_prod.csv", index=False); pd.DataFrame(dict(title=x.path, path=x.path)).to_csv(D / "red_prod.csv", index=False); print(len(x), "products", p.j.nunique(), "companies")
