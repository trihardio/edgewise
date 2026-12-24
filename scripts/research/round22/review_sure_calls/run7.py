"""Why the 2009 pick flips: the bill series, and bills credited a day later than they are taken off."""
from run2 import *
RS = Path(__file__).resolve().parents[2]
q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["rf"]).rf; q.index = pd.to_datetime(q.index); q = q.reindex(x.index).fillna(0)
print("lab bills against mine: same day", round((q - x.rf).abs().max() * 1e4, 3), "bp; mine shifted -1", round((q - x.rf.shift(-1)).abs().max() * 1e4, 3), "bp")
i = (x.index.year < 2009); sg = signals(x)["V25T"]
for n, rf in (("mine", x.rf), ("lab's", q)):
    z = x.assign(rf=rf)
    for h in HS:
        o = book(z, sg, h, .05)[0]; late = o - rf.values + rf.shift(1).fillna(0).values   # the lab credits bills of day t on t+1
        f = lambda a: round(float(sharpe((a - rf.values)[i][1:, None])[0]), 3); print(n, "bills, hold", h, "training Sharpe", f(o), "| bills credited a day late", f(late))
z = x.assign(rf=q); r, p, *_ = full(z); print("whole chain on the lab's bills", stats(r, z), "2009 pick", keys[p[2009]], "2009", years(r)[2009])
