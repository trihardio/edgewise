"""Do Polymarket wallets that won keep winning? Pick on answers already known, then copy their next market orders 1 cent worse."""
import json, sys, glob, numpy as np, pandas as pd
rows = []
for SRC in sys.argv[1:] or ["pm_all"]:
    m = pd.read_parquet(f"data/{SRC}_weekly.parquet", columns=["id", "ev", "win", "closed", "end"]).drop_duplicates("id").set_index("id"); m["out"] = m.closed.fillna(m.end); m["o"] = [x.timestamp() for x in m.out]
    for l in open(f"data/{SRC}_tr.jsonl"):
        x = json.loads(l)
        if x["id"] not in m.index: continue
        z = m.loc[x["id"]]
        for t, p, s, o, n, w in x["tr"]:
            v = z.win if o == 0 else 1 - z.win
            if s == "S": p, v = 1 - p, 1 - v                 # selling one side is buying the other
            if .03 < p < .97 and n * p >= 2 and t < z.o: rows.append((w, x["id"], z.ev, t, p, v, n * p, z.o))
d = pd.DataFrame(rows, columns="w id ev t p v usd out".split()); print(len(d), "market orders", d.w.nunique(), "wallets; all takers: cents an order", round((d.v - d.p).mean() * 100, 2))
g = d.sort_values("t").groupby(["w", "id"]).first().reset_index(); g["e"] = g.v - g.p           # one row a wallet and market: its first order
def go(cut, end, minn, top):
    a = g[g.out < cut]; s = a.groupby("w").e.agg(["mean", "std", "size"]); s = s[s["size"] >= minn]; s["t"] = s["mean"] / (s["std"] + .05) * s["size"] ** .5; f = g[(g.t >= cut) & (g.t < end)]; o = []
    for nm, pick in (("best", s.t.nlargest(top).index), ("worst", s.t.nsmallest(top).index), ("any", s.index)):
        q = f[f.w.isin(pick)]; p = (q.p + .01); r = (q.v - p - .05 * p * (1 - p)) / p; e = r.groupby(q.ev).mean(); o.append(f"{nm} n{len(q)} ev{len(e)} raw {q.e.mean() * 100:5.1f}c roi {e.mean() * 100:5.1f}% t {e.mean() / e.std() * len(e) ** .5:5.2f}")
    return f"wallets {len(s)}: " + " | ".join(o)
T = lambda s: pd.Timestamp(s).timestamp()
for a, b in (("2025-01-01", "2025-07-01"), ("2025-07-01", "2026-01-01"), ("2026-01-01", "2026-07-01"), ("2026-07-01", "2026-12-22")):
    for mn, tp in ((10, 50), (10, 200), (30, 50)): print(a, f"min{mn} top{tp}", go(T(a), T(b), mn, tp))
