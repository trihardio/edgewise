"""Stage 12: how much of the flow book's v2 comes from the same leak? Rebuild it with the positioning facts masked below a rank, and without its top-150 slice."""
from base import *
import v2 as V
from core import Sig
P = Panel()
def show(nm, T): log("s12", nm, pnl(P, T))
b = V.book_v2(P); show("flow v2 no trend, as built", b)
G = Sig(P); r = P.rank.to_numpy()
G.R = {k: (np.where(r <= 80, x, np.nan) if k in ("flow_oi7", "flow_oi28", "ls7", "ls_chg", "oi7", "oi30", "tta7") else x) for k, x in G.R.items()}
show("flow v2, positioning only at rank<=80", V.book_v2(P, G))
V.UNI = {40: .5, 80: .5}; show("flow v2, only top 40 and 80", V.book_v2(P))
