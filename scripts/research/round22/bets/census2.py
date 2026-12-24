"""What trades: contracts by series since 4 November in every category of the wide list."""
from lib import *
L = pd.read_parquet(D / "data/wide/list.parquet").drop_duplicates("t"); g = L.groupby("s").agg(cat=("cat", "first"), ev=("e", "nunique"), mk=("t", "size"), vol=("vol", "sum")); g["perday"] = (g.vol / 49).round(); g = g[g.ev >= 12].sort_values("vol", ascending=False); print(len(g)); print(" ".join(f"{s}:{r.ev}/{int(r.perday)}" for s, r in g.head(110).iterrows()))
