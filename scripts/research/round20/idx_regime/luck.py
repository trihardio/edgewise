"""Is the dial better than the same on/off pattern at the wrong time? The chosen yearly dial, slid around the calendar by 250 sessions or more, 500 draws. Also constant exposure at the same average."""
from rot import *
F, Y, cash, idx, R, B, on, off = setup(); W = dials(F, R); rng = np.random.default_rng(7); X = F.X
A = {"IHSG": (X.pct_change().fillna(0), .006, 2008, "2004"), "top45": (F.bk, .0061, 2008, "2004"), "next100": (F.bs, .008, 2008, "2004"), "book mix": (on["2008":], .007, 2012, "2008")}
for n, (r, c, y0, tr) in A.items():
    r = r["2003":]; Z = pd.DataFrame({k: rot(w, r, cash, "cash", 0., side_on=c) for k, w in W.items()}).sub(cash.reindex(r.index), axis=0); w = pd.Series(np.nan, r.index)
    for y in range(y0, 2027): h = Z.loc[tr:str(y - 1)]; p = (h.mean() / h.std()).sort_values(ascending=False).index[:10]; w.loc[str(y)] = W.reindex(r.index).loc[str(y), p].mean(axis=1)
    w = w[str(y0):]; b = r[w.index]; f = lambda q: rot(pd.Series(q, w.index), b, cash, "cash", 0., side_on=c); z = f(w.to_numpy()); m = met(z); av = float(w.mean())
    D_ = np.array([[*[met(f(np.roll(w.to_numpy(), int(s))))[k] for k in ("cagr", "sh", "dd")]] for s in rng.integers(250, len(w) - 250, 500)]); kc = av * b + (1 - av) * cash.reindex(b.index); mc = met(kc)
    print(f"{n:9s} dial {m['cagr']:.1f}%/Sh {m['sh']:.2f}/DD {m['dd']:.1f} avg {av:.2f} | slid: median {np.median(D_[:, 0]):.1f}%/{np.median(D_[:, 1]):.2f}/{np.median(D_[:, 2]):.1f}, 95th {np.quantile(D_[:, 0], .95):.1f}%/{np.quantile(D_[:, 1], .95):.2f}, share of slides with better Sharpe {np.mean(D_[:, 1] >= m['sh']):.3f}, better DD {np.mean(D_[:, 2] <= m['dd']):.3f} | constant {av:.0%}: {mc['cagr']:.1f}%/{mc['sh']:.2f}/{mc['dd']:.1f}")
