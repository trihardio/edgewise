"""The claimed lean book from its saved weights: G|OKX and GX|OKX in the half years they were chosen. Netted costs once and twice, later fills, coins, and what is held on the last day."""
from p3lib import *
days = rl.days; s1 = len(days) - 2; Z = np.load(H / "data/p3_listed.npz"); W = np.zeros(Z["G|OKX"].shape, "float32"); D1 = days + pd.Timedelta(days=1); first = pd.Timestamp("2025-01-01")
for a, k in zip(pd.date_range(first, periods=4, freq="6MS"), ("GX|OKX", "G|OKX", "GX|OKX", "G|OKX")): m = (D1 >= a) & (D1 < a + pd.DateOffset(months=6)); W[m] = Z[k][m]
z = slice(int(np.searchsorted(D1, first)), s1)
for lag, hour, cost in ((1, 4, .0015), (1, 4, .003), (1, 8, .0015), (1, 12, .0015), (2, 4, .0015), (3, 4, .0015)):
    r, f, can = rl.returns(hour=hour, lag=lag); p, d = rl.pnl(W, r, f, cost); print(f"fill day +{lag} {hour:02d}:00, cost {cost}", sm(pd.Series(p, D1)[z]), "| turnover a day", round(float(d[z].mean()), 2))
r, f, can = rl.returns(); x = pd.Series(rl.pnl(W, r, f, .0015)[0], D1)[z]; o = pd.read_csv(H / "returns_lean_okx_listed.csv", parse_dates=["date"]).set_index("date").ret; assert abs(x - o).max() < 2e-3, abs(x - o).max()                 # they differ on the three days the set changes: only this one pays for the change
x.rename("ret").rename_axis("date").to_csv(H / "returns_lean_okx_listed.csv")
c = (W[z] * (r - f)[z]).sum(0); k = np.argsort(-c); print("coins held", int((np.abs(W[z]).sum(0) > 0).sum()), "coins", tops(W[z], r[z], f[z]), [(rl.C[j][:-4], round(100 * float(c[j]), 1)) for j in k[:6]], "worst", [(rl.C[j][:-4], round(100 * float(c[j]), 1)) for j in k[-4:]])
g = np.abs(W[z]).sum(1); print("money in positions", round(float(g.mean()), 2), "largest weight", round(float(np.abs(W[z]).max()), 3), "| coins a day", round(float((W[z] != 0).sum(1).mean())), "| funding paid a year %", round(float(-(W[z] * f[z]).sum() * 365 / len(x) * 100), 1), "| days with a held coin that had stopped trading", int(((np.abs(W[z]) > 0) & ~can[z]).any(1).sum()))
A = pd.read_parquet(H / "data/p3_listed.parquet"); T = []
for off in range(6):                                                                     # the same choice made in every other month of the half year
    pts = [first] + list(pd.date_range(first + pd.DateOffset(months=off or 6), A.index[-1], freq="6MS")); o, ks = [], []
    for a, b in zip(pts, pts[1:] + [A.index[-1] + pd.Timedelta(days=1)]): p = A[A.index < a - pd.Timedelta(days=1)]; k = (p.mean() / p.std()).idxmax(); ks.append(k); o.append(A.loc[(A.index >= a) & (A.index < b), k])
    T.append(pd.concat(o)); print("set chosen, moved by", off, "months", ks, sm(T[-1]))
print("mean of the six", sm(pd.concat(T, axis=1).mean(axis=1)), "\nevery set from 2025, not chosen", {k: (rl.stat(A[k][first:])["cagr"], rl.stat(A[k][first:])["sharpe"]) for k in A}); p = A; print("choice for January 2027:", (p.mean() / p.std()).round(3).nlargest(3).to_dict())
