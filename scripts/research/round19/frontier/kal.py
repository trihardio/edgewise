"""Kalshi: buy at the real ask one day after the signal, hold to the answer, pay the 7% x p x (1-p) fee. Size filter uses contracts traded up to that day only."""
import json, numpy as np, pandas as pd
from pathlib import Path
D = Path("data/kalshi"); M = {}
for l in open(D / "markets.jsonl"): x = json.loads(l); M.setdefault(x["t"], x)
rows = []
for l in open(D / "candles.jsonl"):
    x = json.loads(l); m = M.get(x["t"]); c = x["c"]
    if not m or len(c) < 4: continue
    f = lambda v: float(v) if v is not None else np.nan
    b, a, v = np.array([f(k[1]) for k in c]), np.array([f(k[2]) for k in c]), np.cumsum([k[3] for k in c]); t = np.array([k[0] for k in c])
    wd = (t // 86400) % 7
    for i in np.where(wd == 0)[0]:
        if i + 1 >= len(c) or i < 2 or not (0 < b[i] < a[i] <= 1): continue
        rows.append((x["t"], m["e"], m["s"], m["cat"], t[i], b[i], a[i], b[i + 1], a[i + 1], v[i], int(m["res"] == "yes"), pd.Timestamp(m["last"] or m["exp"]).timestamp() if (m["last"] or m["exp"]) else np.nan, pd.Timestamp(m["exp"]).timestamp() if m["exp"] else np.nan, t[-1]))
r = pd.DataFrame(rows, columns="t e s cat ts bid ask bid1 ask1 vol yes last exp end".split()); r["mid"] = (r.bid + r.ask) / 2; r["y"] = pd.to_datetime(r.ts, unit="s").dt.year; r["H"] = (r.exp - r.ts) / 86400; r["held"] = (r.end - r.ts) / 86400
r.to_parquet("data/kal_weekly.parquet")
if __name__ == "__main__":
    print(len(r), r.t.nunique(), r.e.nunique(), r.groupby("y").e.nunique().to_dict(), "median spread c", round(((r.ask - r.bid) * 100).median(), 1))
    fee = lambda p: .07 * p * (1 - p); q = r[(r.vol >= 2000) & (r.ask - r.bid <= .06)]
    for side in ("yes", "no"):
        p = q.ask1 if side == "yes" else 1 - q.bid1; hit = q.yes if side == "yes" else 1 - q.yes; mid = q.mid if side == "yes" else 1 - q.mid; ok = (p > .01) & (p < .99)
        for lo, hi in ((.02, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .6), (.6, .8), (.8, .9), (.9, .95), (.95, .985)):
            z = pd.DataFrame(dict(e=q.e, y=q.y, p=p, hit=hit, held=q.held))[ok & (mid >= lo) & (mid < hi)]; z["r"] = (z.hit - z.p - fee(z.p)) / (z.p + fee(z.p)); g = z.groupby("e").r.mean()
            if len(g) < 40: continue
            yy = z.groupby(["y", "e"]).r.mean().groupby("y").agg(["mean", "size"]); print(f"buy {side:3s} {lo:.2f}-{hi:.2f} events {len(g):4d} paid {z.p.mean():.3f} hit {z.hit.mean():.3f} roi {g.mean() * 100:6.1f}% t {g.mean() / g.std() * len(g) ** .5:5.2f} held {z.held.median():.0f}d |", " ".join(f"{k}:{m * 100:.0f}({n})" for k, (m, n) in yy.iterrows()))
