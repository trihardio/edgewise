"""Who are the new short accounts on Binance? Level and price reaction of the all-accounts ratio by kind of coin: sold on Binance spot or not, funding high or low, age. Members only, outside the top 20."""
from crowd import *
import glob
SP = {}
for p in glob.glob(str(ROOT / "data/cache/binance_vision/spot_1d/*.parquet")):
    s = Path(p).stem; t = pd.DatetimeIndex(pd.read_parquet(p, columns=["close"]).index); t = t.tz_localize(None) if t.tz else t; SP[s] = (t.min(), t.max())
import re
bare = lambda s: re.sub(r"^1(?:000)+", "", s)
spot = np.zeros(M.shape, bool)
for j, c in enumerate(C):
    q = SP.get(c) or SP.get(bare(c))
    if q: spot[:, j] = (d >= q[0]) & (d <= q[1] + pd.Timedelta(days=30))
z = np.load(ME / "data/panel.npz", allow_pickle=True); pc = {c: j for j, c in enumerate(z["cols"])}; pd_ = pd.DatetimeIndex(z["days"]); o = pd_.get_indexer(d); J = np.array([pc.get(c, -1) for c in C]); g = lambda k: np.where((J >= 0)[None] & (o >= 0)[:, None], z[k][np.maximum(o, 0)][:, np.maximum(J, 0)], np.nan)
rank, age, pr = g("rank"), g("age"), pd.DataFrame(np.where(np.isfinite(g("vol")), g("cret"), np.nan)); fund = pd.DataFrame(ret - net).rolling(7, min_periods=3).mean().to_numpy()      # funding a long paid, a day
ls = V["B_ls"]; dl = ls.diff(); gl = V["G_ls"]; dg = gl.diff(); base = M & (rank > 20); Qq = pd.PeriodIndex(d, freq="Q"); rows = {}
def ic(a, b, k): x = a.where(k & b.notna()); return x.rank(axis=1).corrwith(b.where(x.notna()).rank(axis=1), axis=1)
G = {"spot on Binance": spot, "no spot": ~spot, "funding above 0.03% a day": fund > 3e-4, "funding below 0": fund < 0, "listed over 2 years": age > 730, "listed under 1 year": age < 365}
for nm, k in G.items():
    k = base & k; lv = pd.Series(np.nanmedian(np.where(k, ls, np.nan), 1), d); c = ic(dl, pr, pd.DataFrame(k)); c.index = d; rows[nm, "level"] = lv.groupby(Qq).median(); rows[nm, "react"] = c.groupby(Qq).mean()
print(pd.DataFrame(rows).loc["2024Q1":].round(2).to_string())
a = pd.DataFrame({"funding vs level, Binance": ic(ls, pd.DataFrame(fund), pd.DataFrame(base)).to_numpy(), "Gate": ic(gl, pd.DataFrame(fund), pd.DataFrame(base)).to_numpy(), "7-day price vs level, Binance": ic(ls, pr.rolling(7).sum(), pd.DataFrame(base)).to_numpy(), "Gate ": ic(gl, pr.rolling(7).sum(), pd.DataFrame(base)).to_numpy(), "level Binance with Gate": ic(ls, gl, pd.DataFrame(base)).to_numpy(), "level Binance with Bybit": ic(ls, V["Y_ls"], pd.DataFrame(base)).to_numpy()}, d).groupby(Qq).mean(); print(a.loc["2023Q4":].round(2).to_string())
# the same coins before and after: did the ratio fall in every coin?
ol = np.nanmedian(np.where(M & (d < "2025-01-01")[:, None] & (d >= "2024-07-01")[:, None], ls, np.nan), 0); nw = np.nanmedian(np.where(M & (d >= "2025-10-01")[:, None] & (d < "2026-04-01")[:, None], ls, np.nan), 0); ok = np.isfinite(ol) & np.isfinite(nw); print("coins in both spans", ok.sum(), "fell in", (nw < ol)[ok].sum(), "median ratio", np.exp(np.median(ol[ok])).round(2), "to", np.exp(np.median(nw[ok])).round(2))
m = pd.Series(np.nanmedian(np.where(base, ls, np.nan), 1), d)["2024-10":"2025-10"].resample("2W").median(); print("half-monthly level", dict(zip(m.index.strftime("%y-%m-%d"), np.exp(m).round(2))))
