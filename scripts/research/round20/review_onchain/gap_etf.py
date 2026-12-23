"""Why my ETF chain and the lab's differ: move my rebuild towards the lab one step at a time."""
import numpy as np, pandas as pd
import etf
from etf import *
px = Px(); x = flows(); lab = pd.read_csv(H.parent / "onchain/returns_etf_flow_follow.csv", index_col=0, parse_dates=True)["ret"]
print("lab csv", st(lab, "2025-01-01"))
def sig40(x):   # percentiles start after 40 days instead of a full window; the vote needs all five
    pr = lambda n: x.rolling(n, min_periods=40).rank(pct=True) - .5; m = lambda n, k: x.shift(1).rolling(n, min_periods=k).mean()
    s = pd.DataFrame({"pos": np.sign(x), "m5": np.sign(x - m(5, 5)), "m20": np.sign(x - m(20, 10)), "p60": np.sign(pr(60)), "p120": np.sign(pr(120))})
    v = s.mean(axis=1).where(s.notna().all(axis=1), 0); s = s.fillna(0); s["vote"] = v; return s
def go(name, sig, a, hours=(4, 8, 12), **k):
    V = grid(px, sig, hours); n, W, p, M = chain(px, V, a=a, **k); n2 = chain(px, V, .0014, a=a, **k)[0]; z = n.loc["2025-01-01":"2026-12-22"]
    print(f"{name:58s}", st(n, "2025-01-01"), "2x", st(n2, "2025-01-01")["cagr"], "| corr with lab", round(z.corr(lab.reindex(z.index)), 2), "| first picks", ["/".join(map(str, v[0])) for v in p.values()], flush=True)
s0, s1 = signals(x), sig40(x)
go("mine", s0, "2024-01-12"); go("+ track record from 20 March 2024", s0, "2024-03-20"); go("+ percentiles from day 40, vote needs all five", s1, "2024-03-20")
go("same, no 04:00 entry", s1, "2024-03-20", (8, 12)); go("mine, no 04:00, track record from 20 March", s0, "2024-03-20", (8, 12))
for a in ("2024-01-12", "2024-02-15", "2024-03-20", "2024-05-01", "2024-07-01"):
    for t in (5, 10, 20, 50): go(f"no 04:00, record from {a}, best {t}", s1, a, (8, 12), top=t)
