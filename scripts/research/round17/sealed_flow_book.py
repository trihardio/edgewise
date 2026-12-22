"""The one sealed read of FREEZE_flow_book.md. Refuses to run twice."""
from pathlib import Path

import audit_book as A
import book as K

done = Path(__file__).with_name("out") / "sealed_flow_book.txt"
assert not done.exists() or done.stat().st_size == 0, "already read once"
B = K.Book(seal=None)
S2 = {"taker7": 1, "fund3": -1, "high90": 1, "clv": 1}
books = {"PRIMARY taker+funding": A.ens(B), "S1 taker only": A.ens(B, {"taker7": 1}),
         "S2 four facts, top 40": A.ens(B, S2, [(40, 7), (40, 14)])}


def show(nm, x):
    s = K.stat(x)
    ys = " ".join(f"{y}:{v:+.1f}" for y, v in (x.groupby(x.index.year).sum() * 100).items())
    print(f"{nm:30} sr{s['sr']:5.2f} yr{s['yr']:6.1f}% dd{s['dd']:5.1f}% months+{s['mwin']:3.0f}%  {ys}")


for nm, W in books.items():
    for k in (1, 2):
        show(f"{nm} {k}x", B.pnl(W, k)["2024-01-01":])
W = books["PRIMARY taker+funding"]
x = B.pnl(W)["2024-01-01":]
show("primary, no best 10 days", x.drop(x.nlargest(10).index))
show("primary, long leg", B.pnl(W.clip(lower=0))["2024-01-01":])
show("primary, short leg", B.pnl(W.clip(upper=0))["2024-01-01":])
h = x.resample("QE").sum() * 100
print("quarters:", " ".join(f"{v:+.1f}" for v in h))
B.net = B.ret.fillna(0)
show("primary, price only", B.pnl(W)["2024-01-01":])
