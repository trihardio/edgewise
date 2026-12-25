"""The fee filter in the books looks one session past the news. The same book with the evening-before fee only; with $1m+ a day; first close as the entry for both; entry 0.3% worse (first five minutes instead of the opening)."""
from final_book import *
b0 = events(); b0 = b0[b0.fee < .5]; a0 = appr(); a0 = a0[a0.fee < .5]
def C(b, a, **kw): return add(avg({(x, H): sim(b[b.gap < np.log(x)], H, **kw) for x in THR for H in HOLD}), three(a, **kw))
K2 = dict(cost=2, borrow=2); show("fee known the evening before", C(b0, a0), C(b0, a0, **K2)); show("$1m+ a day", C(b0[b0.dv > 1e6], a0[a0.dv > 1e6]), C(b0[b0.dv > 1e6], a0[a0.dv > 1e6], **K2)); show("entry at the first close", C(b0.assign(op=0), a0.assign(op=0))); show("entry 0.3% worse", C(b0.assign(hs=b0.hs + .0015), a0.assign(hs=a0.hs + .0015))); show("no hedge", C(b0, a0, hedge=None))
print("SEC-priced share", round((SRC[b0.j.values] == 0).mean(), 2), round((SRC[a0.j.values] == 0).mean(), 2)); show("Yahoo names only", C(b0[SRC[b0.j.values] == 1], a0[SRC[a0.j.values] == 1]))
