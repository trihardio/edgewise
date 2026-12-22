"""Survivor checks on spot to 21 Dec 2026: which coins carry it, bans, all ways of choosing, leverage and the chance of halving. Writes the return files."""
import os; os.environ["KIND"] = "spotx"
from combo import *
W = bookr(picks()["sharpe"]); a, to, g = exact(W); x = line("rotation", a); print("  gross", round(g[-2547:].mean(), 2), "max", round(g.max(), 2), "days in market", round((g[-2547:] > .01).mean(), 2), "turnover/day", round(to[-2547:].mean(), 3))
C = pd.Series((np.vstack([np.zeros((1, W.shape[1])), W[:-1]]) * RET).sum(0), M.cols).sort_values(ascending=False); print("  sum of coin contributions", round(C.sum(), 2), "top", C.head(8).round(2).to_dict(), "worst", C.tail(3).round(2).to_dict())
for n in (1, 3, 5, 10):                                                      # banned coins are never picked: the next strongest takes the slot
    ban = [M.cols.get_loc(q) for q in C.index[:n]]; sv = M.rank.copy(); M.rank.iloc[:, ban] = 9e9; line(f"  never owned its best {n} coins", exact(bookr(picks()["sharpe"]))[0]); M.rank = sv
R = pd.read_pickle("data/sl_R1.pkl"); Gg = pd.read_pickle("data/sl_G1.pkl"); R2 = pd.read_pickle("data/sl_R2.pkl")
z, t = merge(R[["rot", "core"]], Gg[["rot", "core"]]); line("rotation + majors core", z)
for nm, s in (("rotation", x), ("rotation_plus_core", z)): s.rename("ret").rename_axis("date").to_csv(HERE / f"returns_{nm}.csv", float_format="%.6f")
for q in ("rotation_sharpe", "rotation_mar"): (HERE / f"returns_{q}.csv").unlink(missing_ok=True)
b = M.btc.pct_change().fillna(0) * M.regime("btc100")[0].shift(1, fill_value=False); b = b - .0012 * M.regime("btc100")[0].shift(1, fill_value=False).astype(float).diff().abs().fillna(0); b = b["2020":]
line("BTC over its 100-day mean, costs", b); line(" at rot+core volatility", b * (z.std() / b.std()))
print("since 2022: rot", {k: round(float(v), 2) for k, v in stat(x["2022":]).items()}, "| rot+core", {k: round(float(v), 2) for k, v in stat(z["2022":]).items()}, "| BTC trend", {k: round(float(v), 2) for k, v in stat(b["2022":]).items()}, "| corr rot-BTCtrend", round(float(x.corr(b)), 2))
rng = np.random.default_rng(5)
def halve(s, yrs=3, n=2000, blk=20):
    v = np.log1p(np.maximum(s.to_numpy(), -.99)); T = yrs * 365; st = rng.integers(0, len(v) - blk, (n, T // blk + 1)); p = v[(st[..., None] + np.arange(blk)).reshape(n, -1)[:, :T]].cumsum(1); return 100 * (p.min(1) < np.log(.5)).mean()
for nm, sR, sG in (("rotation", R[["rot"]], Gg[["rot"]]), ("rot+core", R[["rot", "core"]], Gg[["rot", "core"]])):
    for L in (1, 1.5, 2, 3): y, t = merge(sR, sG, cap=L, mult=L, fin=.10); line(f"{nm} at {L}x (cap {L}x gross)", y); print("     chance of losing half within 3 years: all years", round(halve(y)), "%, from 2022 on only", round(halve(y["2022":])), "%")
