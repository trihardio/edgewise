"""Deleted from an MSCI index: buy at (or just after) the effective close, when the forced sellers are done. Net of fees and one tick a side."""
from ln import *
p = load("2014-06-01"); idx, pos = p["idx"], p["pos"]; C, O, tk, ns, v20, tr = (p[k] for k in ("Cf", "O", "tick", "nosell", "v20", "tr")); X = p["X"]; U = p["U"]
e = pd.read_csv(ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_events.csv", parse_dates=["announce", "effective"]).drop_duplicates(["announce", "code", "flow"]); e = e[e.code.isin(pos)]
rows = []
for q in e.itertuples():
    j = pos[q.code]; a = idx.searchsorted(q.announce, "right") - 1; f = idx.searchsorted(q.effective, "right") - 1
    if f + 2 >= len(idx) or not tr[f, j]: continue
    d = dict(rev=q.review, y=q.effective.year, code=q.code, flow=q.flow, l=q.lists, v=v20[f - 1, j] / 1e9 if np.isfinite(v20[f - 1, j]) else 0, fall=C[f, j] / C[a, j] - 1, effd=C[f, j] / C[f - 1, j] - 1, f=f, j=j, tick=tk[f, j])
    pc = C[f, j] * (1 + tk[f, j]) * 1.0015; po = O[f + 1, j] * (1 + tk[f + 1, j]) * 1.0015 if np.isfinite(O[f + 1, j]) else np.nan
    for h in (1, 3, 5, 10, 20, 40, 60):
        t = f + h
        if t >= len(idx): continue
        while t < len(idx) - 1 and (ns[t, j] or not tr[t, j]): t += 1
        s = C[t, j] * (1 - tk[t, j]) * .9975; d[f"c{h}"] = 100 * (s / pc - 1); d[f"o{h}"] = 100 * (s / po - 1); d[f"m{h}"] = 100 * np.nanmean(np.where(U[f], C[t] / C[f] - 1, np.nan))
    rows.append(d)
R = pd.DataFrame(rows); R.to_parquet(D / "msci_trades.parquet"); S = R[R.flow == "SELL"]; print(S.v.describe().round(1).to_dict(), "n rev", S.rev.nunique())
def st(g, k): x = g[k].dropna(); r = g.dropna(subset=[k]).groupby("f")[k].mean(); return f"{x.mean():+.1f}/{x.median():+.1f} t{r.mean() / r.std() * len(r) ** .5:+.1f} w{100 * (x > 0).mean():.0f}"
for nm, g in (("all", S), ("v>=1bn", S[S.v >= 1]), ("v>=5bn", S[S.v >= 5]), ("standard", S[S.l.str.contains("st_del")]), ("small", S[~S.l.str.contains("st_del")]), ("fell>10%", S[S.fall < -.10]), ("fell<10%", S[S.fall >= -.1]), ("effday<-3%", S[S.effd < -.03]), ("effday>=-3%", S[S.effd >= -.03]), ("ADDS", R[R.flow == "BUY"])):
    print(f"{nm:<12} n{len(g)} r{g.rev.nunique()}", " ".join(f"c{h} {st(g, f'c{h}')} o {g[f'o{h}'].mean():+.1f} mkt {g[f'm{h}'].mean():+.1f} |" for h in (1, 3, 5, 10, 20, 40)), flush=True)
g = S[S.v >= 1]; print(g.groupby("y")[["c5", "o5", "m5", "c10", "o10", "c20", "o20", "m20", "c40"]].mean().round(1).assign(n=g.groupby("y").size()).T.to_string())
log("c2_del", 12, "entry close or open, 6 holds, splits")
