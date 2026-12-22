"""R1m: entry on a closed minute, exit on the hourly grid (first hourly close with the gap under Y, or T hours). One pair a coin."""
import numpy as np
import pandas as pd
from common import H, Panel

P = Panel("design", "po pc so sc fr")
g = P.pc / P.sc - 1
CF, side = np.nancumsum(np.nan_to_num(P.fr), 0), P.side()
col = {s: j for j, s in enumerate(P.syms)}
E = pd.read_parquet(H / "cache/m1in_design.parquet")
E["j"] = E.sym.map(col)
E["h"] = P.idx.searchsorted(E.t, side="right") - 1                                 # hour bar that holds the fill
rows = []
for x in (.0075, .01, .015, .02):
    for y, T in ((.0, 24), (.0, 72), (.002, 24), (.002, 4)):
        for px in ("o", "v"):
            z = E[E.x == x].sort_values("t")
            out, busy = [], {}
            for q in z.itertuples():
                if busy.get(q.j, -1) > q.h or q.h + T + 2 >= len(g):
                    continue
                w = g[q.h:q.h + T, q.j]
                k = np.flatnonzero(w < y)
                e = q.h + (k[0] + 1 if len(k) else T)
                while e < len(g) - 1 and not np.isfinite(P.so[e, q.j] + P.po[e, q.j]):
                    e += 1
                s, p = (q.so, q.po) if px == "o" else (q.vso, q.vpo)
                net = ((P.so[e, q.j] - s) - (P.po[e, q.j] - p)) / s + CF[e, q.j] - CF[q.h, q.j] - 2 * side[q.j]
                out.append((q.t, e - q.h, net * 100))
                busy[q.j] = e
            d = pd.DataFrame(out, columns=["t", "h", "net"]).dropna()
            r = dict(x=x * 100, y=y * 100, T=T, fill=px, n=len(d), hold=d.h.mean())
            for nm, m in (("odd", d.t.dt.quarter % 2 == 1), ("even", d.t.dt.quarter % 2 == 0)):
                r[f"net_{nm}"], r[f"win_{nm}"] = d.net[m].mean(), (d.net[m] > 0).mean() * 100
            r["years"] = " ".join(f"{a}:{v.mean():+.2f}/{len(v)}/{(v > 0).mean()*100:.0f}%" for a, v in d.groupby(d.t.dt.year).net)
            rows.append(r)
t = pd.DataFrame(rows).round(2)
t.to_csv(H / "r1m.csv", index=False)
print(t.to_string(index=False))
