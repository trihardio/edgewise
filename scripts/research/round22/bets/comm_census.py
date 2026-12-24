"""What trades in Kalshi's commodity series since 4 November."""
from lib import *
L = pd.read_parquet(D / "data/wide/list_comm.parquet"); print("markets", len(L), "series", L.s.nunique()); g = L.groupby("s").agg(fr=("freq", "first"), ev=("e", "nunique"), mk=("t", "size"), v=("vol", "sum"), st=("st", "first"), h=("open", "min")).sort_values("v", ascending=False); g = g[g.v > 0]
print(" ".join(f"{s[2:]}:{str(r.fr)[:3]}/{r.ev}ev/{r.mk}/{int(r.v / 50)}/{str(r.st)[:3]}" for s, r in g.iterrows()))
