"""Notice Night: buy at the close before a notice is due, sell at the next open. Rule book by date; the version is chosen each January from earlier years only. Costs 0.05% a side in the stock; hedge (short Nasdaq futures for the night) 0.01% a side."""
from ev1 import *
f = pd.read_parquet(D / "ev1.parquet"); A = pd.read_parquet(D / "ann_names.parquet"); low = pd.read_parquet(D / "low.parquet"); low = low[~low.t.isin(["WBD", "CRWD", "ORLY", "NWSA", "SMCI", "CERN", "LLTC", "SPLS", "FTNT"])]
f["raw"] = [N[i][h] if s + 1 + h < T else np.nan for i, s, h in zip(f.index, f.s, f.h)]; f["d1"] = [str(days[s + 1 + h])[:10] if s + 1 + h < T else "" for s, h in zip(f.s, f.h)]; C, CH = .001, .0002
TR = {"every month": set(f.s), "under 10 bp twice": set(low.s), "under 9 bp the second time": set(low.s[low.w2 < 9])}
ev = events(); q26 = ev[(ev.kind == "quarter") & (ev.side == "add")]; qa = int(q26.a.iloc[0]); m5 = f[(f.d == "2026-05-29") & (f["rank"] <= 4)]      # four members ranked past 125 at 29 May 2026: the first four in line, notice after the close of 11 June
def nights(tr, k, dec, hedge):
    """list of (first session after the notice, return on the money placed)"""
    o = []
    for s, g in f[f["rank"] <= k].groupby("s"):
        d = g.d1.iloc[0]
        if not d or d[5:7] == "12" or d >= "2026-05-01": continue
        if s in TR[tr]: o.append((d, g.raw.mean() - C - (on[ix(d)] + CH if hedge else 0)))
    if dec:
        for s, g in A.groupby("s"): o.append((str(days[s + 1])[:10], np.nanmean(g.raw) - C - (on[s + 1] + CH if hedge else 0)))
    h = [N[i][list(days).index(days[qa]) - s - 1] for i, s in zip(m5.index, m5.s)]; o.append((str(days[qa])[:10], np.mean(h) - C - (on[qa] + CH if hedge else 0))); return pd.DataFrame(sorted(o), columns=["d", "r"])
if __name__ == "__main__":
    V = {(tr, k, dec): nights(tr, k, dec, True) for tr in TR for k in (1, 2, 3) for dec in (0, 1)}; Yy = range(2012, 2027); tab = {}
    for v, x in V.items():
        x["y"] = x.d.str[:4].astype(int); tab[v] = x.groupby("y").r.sum().reindex(Yy, fill_value=0.); print(v, "nights", len(x), "mean", f"{100*x.r.mean():+.2f}% t{x.r.mean()/x.r.std()*len(x)**.5:.1f} up{100*(x.r>0).mean():.0f}% a year {100*tab[v].mean():+.1f} | 2017 on {100*tab[v].loc[2017:].mean():+.1f}")
    ch = []
    for y in range(2015, 2027):
        best = max(V, key=lambda v: (lambda q: q.r.mean() / q.r.std() * len(q) ** .5 if len(q) > 5 else -9)(V[v][V[v].y < y])); x = V[best][V[best].y == y]; ch.append(x.assign(v=str(best))); print(y, best, f"{100*((1+x.r).prod()-1):+.1f}%", len(x), end=" | ")
    c = pd.concat(ch); c.to_parquet(D / "night_chain.parquet"); r = c.r; print("\nROLLING 2015-26", f"nights {len(r)} mean {100*r.mean():+.2f}% t{r.mean()/r.std()*len(r)**.5:.1f} up {100*(r>0).mean():.0f}% worst {100*r.min():.1f} a year {100*((1+r).prod()**(1/12)-1):+.2f}%")
    for nme, hedge in (("hedged", True), ("not hedged", False)):
        x = nights("every month", 1, 1, hedge); print("published rule, every month first in line + December forecast", nme, f"{len(x)} nights {100*x.r.mean():+.2f}% t{x.r.mean()/x.r.std()*len(x)**.5:.1f} up {100*(x.r>0).mean():.0f}%", " ".join(f"{y}:{100*g:+.1f}" for y, g in x.groupby(x.d.str[:4]).r.sum().items()))
