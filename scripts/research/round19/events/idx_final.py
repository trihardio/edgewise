"""Freeze the rolling chain, the current-year pick, the return files, and the last checks."""
from idx_chain import *
f = lambda n, r: print(f"{n:40s}", {k: (float(v) if not isinstance(v, dict) else {a: float(b) for a, b in v.items()}) for k, v in ix.stat(r).items()})
c, log = chain(); c.rename("ret").rename_axis("date").to_csv(ix.H / "returns_idx_event_book.csv", float_format="%.6f")
po = pd.concat([book(events(P=pick(RP, y), S=False, H=None), 20, start="2023-07-20")[0].loc[str(y)] for y in (2024, 2025, 2026)]); f("P only, rolling, 20 slots", po)
print("pick for 2027:", pick(RP, 2027), pick(RH, 2027)); X = pd.read_parquet(ix.H / "data/idx_daily.parquet")["ID"].dropna().pct_change(); h = X[X.index >= "2024"]; f("IHSG 2024-26", h); z = c[c.index >= "2024"]; f("IHSG at the book's volatility", h * float(z.std() / h.std()))
print("corr with IHSG", round(float(z.corr(h.reindex(z.index).fillna(0))), 2), "beta", round(float(z.cov(h.reindex(z.index).fillna(0)) / h.var()), 2))
rng = np.random.default_rng(0); v = z.values; k = len(v); L = 20; W = []
for b in range(3000): i = (rng.integers(0, k - L, k // L + 1)[:, None] + np.arange(L)).ravel()[:244]; e = np.cumprod(1 + v[i]); W.append((e[-1] - 1, (e / np.maximum.accumulate(e)).min(), e.min()))
W = np.array(W); print("one-year bootstrap: 5th pct %.0f%%, median %.0f%%, chance of a losing year %.0f%%, chance of being down half %.1f%%" % (np.percentile(W[:, 0], 5) * 100, np.median(W[:, 0]) * 100, (W[:, 0] < 0).mean() * 100, (W[:, 2] < .5).mean() * 100))
r, t, e = book(events(P=log[2025][0], H=(*log[2025][1], False)), 20, start="2024-01-02"); print(t.groupby("k").ret.agg(["count", "mean", "median"]).round(3).to_csv(sep=" ")); s = t.sort_values("ret"); print("best", s.tail(6)[["code", "k", "in", "ret"]].round(2).values.tolist()[-6:]); print("exposure", e)
top = set(s.tail(5).code + s.tail(5)["in"].astype(str)); ev = events(P=log[2025][0], H=(*log[2025][1], False)); bad = ev.apply(lambda q: names[q.j] + str(D[int(q.i)]) in top, axis=1); f("same version without its 5 best trades", book(ev[~bad], 20, start="2024-01-02")[0])
