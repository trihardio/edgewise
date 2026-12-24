"""Trading band on the Vote Book: how it is really made (entry limit or resizing limit), chosen each January from earlier years, against random refusals. band.py old|new"""
from eng import *
w = sys.argv[1]; s = D(w); i = s.at("2011-01-01")
def target(WL, WN, a=.5, fl=.015, x=1.25): W = a * WL.astype("float64") + (1 - a) * WN; W = np.where(W < fl, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
def W5(tag=""): return target(np.load(s.path / f"WL{tag}.npy"), sum(np.load(s.path / f"WN{p}{tag}.npy") for p in range(5)) / 5)
W = W5(); np.save(s.path / "W5.npy", W.astype("float32"))
V = {f"both {b}": dict(band=b / 100) for b in (.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6)} | {f"entry {b}": dict(band=.01, bandn=b / 100) for b in (1.5, 2, 2.5, 3, 3.5, 4, 5)} | {f"resize {b}": dict(band=b / 100, bandn=.01) for b in (2, 3, 4, 5)} | {f"edge {b}": dict(band=b / 100, bandn=.01, edge=1) for b in (1, 2, 3, 4)}
excess = lambda r: r - s.rate
def chain(R, y0=2013):                                            # every January the version with the best Sharpe over bills since 2011
    o, p = [], {}
    for Y in range(y0, 2027):
        h = R[(R.index >= "2011") & (R.index.year < Y)].sub(pd.Series(s.rate, s.days), axis=0).dropna(); k = (h.mean() / h.std()).idxmax(); p[Y] = k; o.append(R.loc[R.index.year == Y, k])
    return pd.concat(o), p
for cx in (1., 2.):
    R = {}; T = {}
    for k, v in V.items(): q = s.account(W, cx=cx, **v); R[k] = q["ret"]; T[k] = q["turn"][i:].mean() * 243, q["inv"][i:].mean()
    R = pd.DataFrame(R); b = R["both 1"]
    if cx == 1: R.to_parquet(ME / f"data/band_{w}.parquet")
    for k in V: z = st(R[k], b); print(f"{w} cx{cx:.0f} {k:10s} {z['cagr']:.1f}% Sh {z['sh']:.2f} DD {z['dd']:.0f} dSh {z['dsh']:+.2f} eq {z['eq']:.1f} t/o {T[k][0]:.1f} inv {T[k][1]:.2f}")
    for nm, sub in (("both", [k for k in V if k[:4] == "both"]), ("all", list(V))): c, p = chain(R[sub]); line(f"{w} cx{cx:.0f} chosen each January: {nm}", c, b, "2013"); print("   ", list(p.values()))
    line("   band 1% same years", b, None, "2013"); line("   mean of all bands 1-5", R[[k for k in V if k[:4] == "both" and 1 <= float(k[5:]) <= 5]].mean(axis=1), b, "2013")
# is a bigger target a better stock? next-open to open five days on, against the other names of the book
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); f5 = np.full_like(O, np.nan); f5[:-6] = np.clip(O[6:] / O[1:-5] - 1, -.6, 1.5); rows = []
for t in range(i, s.T - 6):
    j = np.flatnonzero(W[t] > 0); 
    if len(j) > 3: x = f5[t, j]; rows.append(pd.DataFrame(dict(t=t, w=W[t, j], x=x - np.nanmean(x))))
q = pd.concat(rows); q["b"] = pd.cut(q.w, [0, .02, .03, .04, .06, 1]); g = q.groupby(["t", "b"], observed=True).x.mean().unstack(); print("5-day return over the book's other names by target size, % (t with 5-day overlap removed):", {str(c): (round(100 * g[c].mean(), 2), round(g[c].mean() / g[c].std() * (g[c].count() / 5) ** .5, 1)) for c in g})
# random refusals of the same size: whole name-episodes dropped until as little is invested as with the 4% band
rng = np.random.default_rng(1); on = W > 0; st_ = on & ~np.vstack([np.zeros((1, s.N), bool), on[:-1]]); ep = np.cumsum(st_, 0) + np.arange(s.N) * 10000; tgt = s.account(W, band=.04)["inv"][i:].mean(); base = s.account(W)["ret"]; z = []
b1 = s.account(W)["inv"][i:].mean(); keep = tgt / b1; u, inv = np.unique(ep, return_inverse=True); inv = inv.reshape(ep.shape)
for _ in range(20): r = s.account(np.where((rng.random(len(u)) < keep)[inv], W, 0))["ret"]; z.append(st(r, base)["dsh"])
print(f"{w} random refusal of {1 - keep:.0%} of the names: dSh mean {np.mean(z):+.2f} sd {np.std(z):.2f} best {max(z):+.2f}; the 4% band {st(s.account(W, band=.04)['ret'], base)['dsh']:+.2f}")
