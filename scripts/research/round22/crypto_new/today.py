"""What the Gate Crowd Book would open on the last day of the panel, with the four facts behind each coin."""
from f3 import *
from f5 import comp
F = comp(U); W = sleeves(F, U, 1); t = len(P.idx) - 1; X = facts(U); d = pd.DataFrame({k: v[t] for k, v in X.items()}, index=P.cols); d["score"], d["w"] = F[t], W[t]; d = d[d.w != 0].sort_values("score"); print(P.idx[t].date(), "one of 14 sleeves; sides", (d.w > 0).sum(), (d.w < 0).sum())
print("LONG", d[d.w > 0].tail(8).round(2).to_string()); print("SHORT", d[d.w < 0].head(8).round(2).to_string())
