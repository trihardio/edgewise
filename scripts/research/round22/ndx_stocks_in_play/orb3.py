"""H3 and H4: the opening range break on fresh stock-days (picks4, bars 09:20-10:31, afterwards the day's high and low tell if the stop was hit; 20 bps of room, because the consolidated extremes lie a little outside the LSE ones). Entry on a stop order at the range's edge, by 10:30."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; q = pd.read_parquet(D / "picks4.parquet"); q = q[q.tag.isin(["E", "N"])][["d", "ls", "sym", "tag"]]
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume", "d", "ls"]).merge(q[["d", "ls"]], on=["d", "ls"]) for f in glob.glob(str(D / "min/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute - 570; m = m[(m.k >= 0) & (m.k <= 60)].sort_values(["d", "ls", "k"])
p = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "o", "h", "l", "c", "xg", "atr", "adv", "sday"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 5e7)]); f = np.load(D / "fut.npz"); es = pd.DataFrame(f["ES_o"][:, 10:71], index=pd.to_datetime(f["ES_d"])); ec = pd.Series(f["ES_c"][:, 399], index=es.index); rows = []
for (d, s, tag), g in m.merge(q, on=["d", "ls"]).groupby(["d", "sym", "tag"]):
    e = p[(p.d == d) & (p.sym == s)]
    if len(e) == 0 or d not in es.index: continue
    e = e.iloc[0]; lo0 = g.open.iloc[0]
    if abs(lo0 / e.o - 1) > .02 or g.k.iloc[0] > 2: continue
    for n in (5, 15, 30):
        r, a = g[g.k < n], g[g.k >= n]; hi, lo = r.high.max(), r.low.min()
        for sd in (1, -1):
            hit = a[(a.high > hi) if sd > 0 else (a.low < lo)]; x = np.nan
            if len(hit):
                b = hit.iloc[0]; en = max(b.open, hi) if sd > 0 else min(b.open, lo); st = lo if sd > 0 else hi; z = a[a.k > b.k]; stopped = ((z.low < st).any() or e.l < min(g.low.min(), st) * .998) if sd > 0 else ((z.high > st).any() or e.h > max(g.high.max(), st) * 1.002); out = st if stopped else e.c; x = sd * (out / en - 1) - (13 if b.k < 30 else 7) / 1e4 - 1e-3 - sd * (0 if stopped else ec[d] / es.loc[d, int(b.k)] - 1)
            rows.append((d, tag, n, sd, np.sign(e.xg), x))
o = pd.DataFrame(rows, columns=["d", "tag", "n", "sd", "gap", "x"]).dropna(); st = lambda r: f"{r.x.mean() * 1e4:7.1f} bps net t{r.x.mean() / (np.sqrt(((r.x - r.x.mean()).groupby(r.d).sum() ** 2).sum()) / len(r)):5.1f} n{len(r):5d} win {(r.x > 0).mean():.0%} years up {(r.groupby(r.d.dt.year).x.mean() > 0).sum()}/{r.d.dt.year.nunique()}"
print("fresh stock-days", m.groupby(["d", "ls"]).ngroups)
for n in (5, 15, 30): z = o[o.n == n]; print(n, "min | short only", st(z[z.sd < 0]), "| long only", st(z[z.sd > 0]), "| with gap", st(z[z.sd == z.gap]), "| against", st(z[z.sd != z.gap]))
z = o[(o.n == 30)]; print("earnings gaps, 30 min with gap", st(z[(z.tag == "E") & (z.sd == z.gap)]), "| no filing", st(z[(z.tag == "N") & (z.sd == z.gap)]))
