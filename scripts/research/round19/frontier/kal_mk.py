"""Kalshi as the bookmaker: rest an order that sells the long shot (buys the 80-98% side) at today's best price on that side, wait up to 5 days, hold to the answer.
A resting order counts as filled only when real trades went one tick THROUGH it. Maker fee 1.75% x p x (1-p). Contracts traded before the signal must be 2,000+."""
import json, numpy as np, pandas as pd
M = {}
for l in open("data/kalshi/markets.jsonl"): x = json.loads(l); M.setdefault(x["t"], x)
def sim(wait=5, improve=0.0, through=.01):
    R = []
    for l in open("data/kalshi/mk.jsonl"):
        x = json.loads(l); m = M[x["t"]]; c = np.array([[np.nan if v is None else v for v in k] for k in x["c"]], float)
        if len(c) < 5: continue
        t, b, a, ph, pl, v = c[:, 0], c[:, 1], c[:, 2], c[:, 3], c[:, 4], np.cumsum(c[:, 7]); yes = m["res"] == "yes"
        for i in np.where((t // 86400) % 7 == 0)[0]:
            if i < 2 or i + 1 >= len(t) or v[i] < 2000 or not (0 < b[i] < a[i] < 1): continue
            mid = (a[i] + b[i]) / 2
            if .015 < mid < .2: side, lim = "sell yes", a[i] - improve; hit = [j for j in range(i + 1, min(i + 1 + wait, len(t))) if ph[j] >= lim + through - 1e-9]; pay = 1 - lim; win = not yes
            elif .8 < mid < .985: side, lim = "sell no", b[i] + improve; hit = [j for j in range(i + 1, min(i + 1 + wait, len(t))) if pl[j] <= lim - through + 1e-9]; pay = lim; win = yes
            else: continue
            if not .5 < pay < .995: continue
            j = hit[0] if hit else -1; fee = .0175 * pay * (1 - pay)
            R.append((m["e"], m["cat"], side, t[i], a[i] - b[i], mid if side == "sell yes" else 1 - mid, pay, j >= 0, win, (win - pay - fee) / (pay + fee), t[j] if j >= 0 else np.nan, t[-1], x["t"]))
    return pd.DataFrame(R, columns="e cat side ts sp shot pay fill win r tin tout t".split())
def show(z, nm):
    g = z.groupby("e").r.mean(); y = z.assign(y=pd.to_datetime(z.ts, unit="s").dt.year).groupby(["y", "e"]).r.mean().groupby("y").agg(["mean", "size"])
    if len(g) > 20: print(f"{nm:34s} ev {len(g):4d} pay {z.pay.mean():.3f} won {z.win.mean():.3f} roi {g.mean() * 100:5.2f}% t {g.mean() / g.std() * len(g) ** .5:5.2f} held {((z.tout - z.tin) / 86400).median():.0f}d |", " ".join(f"{k}:{a * 100:.1f}({int(n)})" for k, (a, n) in y.iterrows()))
if __name__ == "__main__":
    for imp in (0., .01):
        d = sim(improve=imp); print("improve", imp, "rows", len(d), "filled", round(d.fill.mean(), 2), "win if filled", round(d[d.fill].win.mean(), 3), "if not", round(d[~d.fill].win.mean(), 3))
        for s in ("sell yes", "sell no"):
            for lo, hi in ((.015, .05), (.05, .1), (.1, .2)): show(d[d.fill & (d.side == s) & (d.shot >= lo) & (d.shot < hi)], f"{s} {lo}-{hi}")
