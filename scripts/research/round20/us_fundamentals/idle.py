"""Filing Drift with its idle money in the sales-breadth switch (SPY or bills) instead of bills; and who filed on a given day (full-text search index of the SEC, no key)."""
from final import *
import json; sys.path.insert(0, str(ME.parent)); from net import get
z = np.load(D / "timer.npz")["chain"]
for c_ in (1., 2.):
    g, n, _ = grid(GR, idle=z, cost=c_); r, _ = roll(g, n, "sh", 5); full(r, f"Filing Drift, idle in the switch chain, {c_:.0f}x costs")
    if c_ == 1.: pd.DataFrame({"date": days[d0:], "ret": np.round(r[d0:], 7)}).to_csv(ME / "returns_filing_drift_switch.csv", index=False)
