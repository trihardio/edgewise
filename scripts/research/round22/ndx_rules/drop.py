"""Thrown out during the year for being too small: what the stock does after it leaves, against the lightest members that stayed on the same day and against December leavers. Buy at the first open without it in the index."""
from wts import *
from picks import legsof
on, idr = [np.nan_to_num(x) for x in etf_oc("QQQ")]; Z = np.load(D / "W.npz"); Ws, WW = Z["s"], Z["W"]
ev = events(); ev = ev[(ev.side == "rem") & ~ev.spin & (ev.eff >= "2012-01-01") & ~ev.deal & ~ev.t.isin(["LMCK", "BATRA", "BATRK"])].copy()
def leg(t, n, e):
    """night and day legs from session e on; the index column first, the panel (dead companies end there) second"""
    b = min(e + 251, T)
    if n >= 0 and np.isfinite(P[e:min(e + 60, b), n]).mean() > .8: j = nj[n]; q = np.nan_to_num(ON[e:b, n]); r = np.nan_to_num(ID[e:b, n]); return q, r
    j = p.col(t, days[e], 200); return legsof(t, j, e, b)[:2] if j >= 0 else None
def exc(l, e, h):
    q, r = l; h = min(h, len(q)); return np.prod(1 + r[:h]) * np.prod(1 + q[1:h]) - np.prod(1 + idr[e:e + h]) * np.prod(1 + on[e + 1:e + h])
rows = []
for r in ev.itertuples():
    if r.e >= T - 2: continue
    l = leg(r.t, r.n, r.e); rows.append((r.eff, r.kind, r.t, *[exc(l, r.e, h) if l is not None and r.e + h < T + (h == 20) * 0 else np.nan for h in (20, 60, 125, 250)]))
    if l is None: print("no price", r.eff, r.t, r.kind)
f = pd.DataFrame(rows, columns=["eff", "kind", "t", "h20", "h60", "h125", "h250"]); f.to_parquet(D / "drop.parquet"); f["y"] = f.eff.str[:4].astype(int)
def show(g, tag):
    for h in ("h20", "h60", "h125", "h250"): x = g.groupby("eff")[h].mean().dropna(); print(f"  {tag} {h[1:]:>3s} sessions {100*x.mean():+.1f}% t{x.mean()/x.std()*len(x)**.5:.1f} median {100*g[h].median():+.1f}% up {100*(g[h].dropna()>0).mean():.0f}% names {g[h].notna().sum()} dates {len(x)}")
show(f[f.kind != "annual"], "during the year"); show(f[(f.kind != "annual") & (f.y != 2020)], "  without 2020"); show(f[f.kind == "annual"], "December")
print("ENDP and others:", " ".join(f"{r.eff[2:7]}{r.t}:{100*r.h125:+.0f}" for r in f[f.kind != "annual"].itertuples()))
c = []
for e in sorted(set(ev[ev.kind != "annual"].e)):
    if e >= T - 126: continue
    k = np.searchsorted(Ws, e) - 1; w = np.where(M[e], WW[k], np.nan); w[[i for i, t in enumerate(nm) if t in ("WBD", "CRWD", "ORLY", "NWSA")]] = np.nan; i = np.argsort(np.where(np.isfinite(w) & (w > 0), w, 9))[:10]; c.append([np.nanmean([exc((np.nan_to_num(ON[e:e + 251, n]), np.nan_to_num(ID[e:e + 251, n])), e, h) for n in i]) for h in (20, 60, 125)])
c = np.array(c); print("the ten lightest that stayed, same days: 20/60/125", (100 * c.mean(0)).round(1), "t", (c.mean(0) / c.std(0) * len(c) ** .5).round(1))
