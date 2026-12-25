"""Weights on one grid: Flow v2 with the list (fill day), Flow without its trend layer, lean two in one, and a Binance-only lean for 2022 and 2023."""
from cg import *
f = pd.read_parquet(V / "data/flow_w.parquet"); g = pd.read_parquet(V / "data/flow_only_w.parquet"); d = f.index.tz_localize(None); sys.path.insert(0, str(V)); from coin_flags import bare
F = pd.read_parquet(V / "data/coin_flags.parquet"); M = np.zeros(f.shape, bool); pos = {}; [pos.setdefault(bare(c), []).append(j) for j, c in enumerate(f.columns)]
for q in F[F.kind.isin(["borrow", "unlock30d5"])].itertuples():
    for j in pos.get(q.coin, ()):
        if q.d0 >= d[0]: a = d.searchsorted(q.d0); M[a:a + int(q.n), j] = True
M[d < "2022-01-01"] = False; W = ban(f.to_numpy(float), M); fill = d + pd.Timedelta(days=1); np.save(D / "W_flow.npy", onto(W, fill, f.columns)); np.save(D / "W_flowonly.npy", onto(ban(g.to_numpy(float), M), fill, g.columns)); print("flow gross by year", pd.Series(np.abs(W).sum(1), fill).groupby(fill.year).mean().round(2).to_dict(), "net", pd.Series(W.sum(1), fill).groupby(fill.year).mean().round(2).to_dict())
sys.path.insert(0, str(RS / "round22/review_coin_books_2")); import lib as L
w = np.load(RS / "round22/review_coin_books_2/data/w.npz"); two = L.ban((w["BG"].astype(float) + w["Gx"]) / 2, w["bad"]); np.save(D / "W_lean.npy", onto(two, L.days, L.C)); print("lean gross", pd.Series(np.abs(two).sum(1), L.days).groupby(L.days.year).mean().round(2).to_dict())
B = L.all243(L.facts("B"), 60); B = L.ban(B, w["bad"]); np.save(D / "W_leanB.npy", onto(B, L.days, L.C)); print("lean Binance only, gross", pd.Series(np.abs(B).sum(1), L.days).groupby(L.days.year).mean().round(2).to_dict(), "first day", L.days[np.flatnonzero(np.abs(B).sum(1))[0]])
