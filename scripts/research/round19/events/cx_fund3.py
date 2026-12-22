"""Short 15 (30, 60) minutes before a deeply negative funding stamp, pay the funding, cover 15 (30, 60) minutes after. Trigger: previous stamp's rate (known)."""
import pandas as pd, numpy as np
x = pd.read_parquet("data/fund_path.parquet"); x = x[x.qv24 > 2e6]; x["d"] = x.t.dt.floor("D"); x["y"] = x.t.dt.year
for sig in ("prev", "nrate"):
    for th in (-.005, -.01, -.015, -.02):
        for a, b in ((-1, 1), (-1, 2), (-1, 4), (-2, 2), (-4, 4), (1, 4), (1, 8)):
            q = x[x[sig] <= th]; f = q.nrate if a < 0 else 0 * q.nrate
            p = -(q[f"o{b}"] / q[f"o{a}"] - 1) + f - .003; g = p.groupby(q.d).mean()
            if (a, b) in ((-1, 1), (-1, 4), (-4, 4), (1, 8)): print(sig, th, a, b, f"n{len(q)} days{len(g)} mean {p.mean()*100:+.2f}% med {p.median()*100:+.2f}% win {(p>0).mean()*100:.0f}% t(day) {g.mean()/g.std()*len(g)**.5:.1f} by y", (p.groupby(q.y).mean() * 100).round(2).to_dict())
