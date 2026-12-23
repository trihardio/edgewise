"""Does asking for a Wikipedia article (as the list stands today) flatter the US part? Same universe rule on every issuer: with article, without, all; dead names; and the raw winners books."""
from rv import *
U = RS / "round19/us_factory/data"; z = np.load(U / "meta.npz", allow_pickle=True); days = pd.DatetimeIndex(z["days"].astype("datetime64[ns]")); a = days.searchsorted(pd.Timestamp("2015-06-01")); D = days[a:]; T = len(D); y = D.year
mm = {k: np.load(U / f"{k}.npy", mmap_mode="r") for k in ("R", "O", "DV20", "MC", "P")}; NN = mm["R"].shape[1]; LAST, END = z["LAST"] - a, z["END"]; keep = []
def uu(J): P = pd.DataFrame(np.array(mm["P"][a:, J])).ffill(limit=5).to_numpy(); return (np.arange(T)[:, None] <= LAST[J][None]) & (np.nan_to_num(np.array(mm["MC"][a:, J])) > 1e9) & (P > 5) & (np.nan_to_num(np.array(mm["DV20"][a:, J])) > 5e6)
for s in range(0, NN, 1000): J = np.arange(s, min(s + 1000, NN)); keep += list(J[uu(J).sum(0) > 0])
J = np.array(keep); u = np.concatenate([uu(J[i:i + 1000]) for i in range(0, len(J), 1000)], 1); art = np.isin(J, pd.read_csv(AT / "map_us.csv").j.unique()); print("ever eligible", len(J), "mapped", art.sum())
g = lambda k: np.concatenate([np.array(mm[k][a:, J[i:i + 1000]]) for i in range(0, len(J), 1000)], 1).astype("f4"); R = g("R"); q = np.flatnonzero((END[J] == 2) & (LAST[J] < T - 1) & (LAST[J] >= 0)); R[LAST[J][q] + 1, q] = -.5; R = np.nan_to_num(R); O = g("O"); O = np.where((O > .5) & (O < 2), O, 1)
oo = np.zeros_like(R); oo[:-1] = (1 + R[1:]) * O[1:] / O[:-1] - 1; n = len(J)
def book(sel, H, k=1.0):
    w = sel.astype("f4"); w /= np.maximum(w.sum(1, keepdims=True), 1); c = np.cumsum(np.vstack([np.zeros((1, n), "f4"), w]), 0, dtype="f8"); W = np.zeros_like(w); W[H - 1:] = (c[H:] - c[:-H]) / H; W = np.vstack([np.zeros((1, n), "f4"), W[:-1]]); x = (W * oo).sum(1); pv = np.vstack([np.zeros((1, n), "f4"), W[:-1] * (1 + oo[:-1])]) / (1 + np.r_[0, x[:-1]])[:, None]; return pd.Series(x - 5e-4 * k * np.abs(W - pv).sum(1), D)["2016-07":].iloc[:-1]
dead = END[J] > 0
print("names a day: all / with article", {t: (int(u[y == t].sum(1).mean()), int((u & art)[y == t].sum(1).mean())) for t in (2016, 2018, 2020, 2022, 2024, 2026)}); e = lambda t: u[np.flatnonzero(y == t)[100]]
print("share with article: later dead vs alive", {t: (round(float(art[e(t) & dead].mean()), 2), round(float(art[e(t) & ~dead].mean()), 2), int((e(t) & dead).sum())) for t in (2016, 2018, 2020, 2022, 2024)})
lp = np.log(np.cumprod(1 + R.astype("f8"), 0)); mo = np.full(lp.shape, np.nan, "f4"); mo[252:] = lp[231:-21] - lp[:-252]
for nm, m in (("all", u), ("with article", u & art), ("without", u & ~art)):
    x = book(m, 21); line(f"equal weight {nm}", x["2019":]); w = pd.DataFrame(np.where(m, mo, np.nan)).rank(axis=1, pct=True).to_numpy() > .9; line(f"  winners top tenth {nm}", book(w, 21)["2019":])
sp = pd.read_csv(RS / "round19/idx52w/data/spy.csv", index_col=0, parse_dates=True).close.pct_change(); line("SPY", sp["2019":"2026-12-18"])
