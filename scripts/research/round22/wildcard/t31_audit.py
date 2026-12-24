"""Audit: (1) does the split repair hide a real loss inside a trade window, (2) do positions change when everything after the signal is cut away, (3) are fills on hours that really traded."""
from weekend_final import *
X = Data(); wins = closures("2026-01-28", "2026-12-24"); J = []
for f in sorted(D.glob("*.parquet")):
    if META.get(f.stem, {}).get("underlyingType") != "EQUITY": continue
    x = pd.read_parquet(f, columns=["o", "c"]); x.index = pd.DatetimeIndex(x.index).tz_localize(None); x = x[~x.index.duplicated()]; j = np.log(x.o / x.c.shift(1)); J += [(f.stem, t_, round(float(np.exp(v)), 3)) for t_, v in j[j.abs() > .28].items()]
J = pd.DataFrame(J, columns=["s", "t", "x"]); inside = J[[any(w[0] + 21 * H <= q <= w[1] + 6 * H for w in wins) for q in J.t]]; print("jumps over 28% between two hours:", len(J), J.head(30).to_string(index=False, header=False).replace("\n", "; ")[:1500]); print("inside a closure window:", inside.to_string(index=False, header=False) if len(inside) else "none")
bad = 0; n = 0
for w in wins[4::3]:
    full = trades(X, w, btc=.2)
    if full is None: continue
    cut = Data.__new__(Data); e = w[1] - DAY + 20 * H
    for k in ("O", "v", "F", "B", "lO", "lB"): y = getattr(X, k).copy(); y.loc[y.index > e] = np.nan; setattr(cut, k, y)
    c = trades(cut, w, btc=.2); n += 1; bad += not (c is not None and c.w.round(9).equals(full.w.round(9)))
print("closures replayed with the future cut away:", n, "positions changed in", bad)
V = {}; z = [(w, trades(X, w, btc=.2)) for w in wins]; dead = tot = 0
for w, q in z:
    if q is None: continue
    for s in q.index:
        if s not in V: y = pd.read_parquet(D / f"{s}.parquet", columns=["qv"]); y.index = pd.DatetimeIndex(y.index).tz_localize(None); V[s] = y.qv
        a, b = V[s].get(w[1] - DAY + 20 * H, 0), V[s].get(w[1] + 3 * H, 0); tot += 1; dead += (a < 2000) or (b < 2000)
print("trades", tot, "with under $2,000 traded in the hour of the fill or the exit:", dead)
