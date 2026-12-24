"""Every combination of scores as a book of picks: n best long, n worst short, held h days. Then the yearly chooser that only sees earlier years."""
import itertools

from rank import *
from sim import book, picks

R = {}
for u, (nm, names) in itertools.product((100, 200), COMBOS.items()):
    sc = combined(names, TOP[u])
    for n, h in itertools.product((5, 10, 20), (3, 7, 14)):
        R[(u, nm, n, h)] = book(picks(sc, n), h)
    print(u, nm, {k[2:]: st(R[k]["2022":])["sharpe"] for k in R if k[:2] == (u, nm)}, flush=True)
R = pd.DataFrame(R)
R.to_parquet(H / "data/c3.parquet")
