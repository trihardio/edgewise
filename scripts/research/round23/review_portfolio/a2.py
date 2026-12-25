"""2. Which Flow Book is in the account: this round's series against round 19's rolling and fixed forms and round 22's file."""
from own23 import *
R = panel(); L = panel(low=1); g = RS / "round19/review_flowbook"
D = pd.DataFrame(dict(r22_flow1=R.flow1, r22_flowc=R.flowc, r19_rolling=csv(g / "rebuilt_flow_grid10.csv"), r19_fixed=csv(g / "rebuilt_flow_v2_fixed.csv"), r23_old_1pct=R.f_old, r23_old_015=L.f_old, r23_net=R.f_net))
D = D["2021":END]; print((((1 + D.fillna(0)).groupby(D.index.year).prod() - 1) * 100).round(1).to_string()); print(D["2022":].corr().round(2).to_string())
q = D["2022":].dropna(); print("a year since 2022", {k: round(100 * float((1 + q[k]).prod() ** (365 / len(q)) - 1), 1) for k in q}, "days", len(q))
q = D["2024-07":].dropna(); print("a year since July 2024", {k: round(100 * float((1 + q[k]).prod() ** (365 / len(q)) - 1), 1) for k in q})
