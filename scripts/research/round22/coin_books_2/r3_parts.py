"""Which part of Big Money Lean earns, and did the break in Binance's ratios hurt it? Simple books from each part: 3-day mean, top and bottom 20%, held 3 days, 1x, no cost and with cost."""
from sim import *
from held import acct
Z = np.load(RR / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True); L = np.load(ME / "data/lean.npz", allow_pickle=True)
d = pd.DatetimeIndex(L["days"]); n = d.searchsorted(pd.Timestamp("2026-12-21")) + 1; M = L["M"][:n]; ret, net, side = L["ret"][:n].astype(float), L["net"][:n].astype(float), L["side"]; al = L["alive"][:n] | (np.abs(ret) > 0)
P = pd.DataFrame(Z["O"].astype(float)).ffill().to_numpy(); g = pd.DatetimeIndex(Z["grid"]); i = pd.Series(range(len(g)), g).reindex(d[:n] + pd.Timedelta(days=1)).to_numpy().astype(int); lp = pd.DataFrame(np.log(P[i]))      # price at the moment the ratios close (24:00 of day D)
V = {f"{e}_{k}": pd.DataFrame(np.log(np.where(Z[f"{e}_{k}"][:n] > 0, Z[f"{e}_{k}"][:n], np.nan))) for e in "BG" for k in ("ttp", "tta", "ls")}
rk = lambda x: pd.DataFrame(np.where(M, x, np.nan)).rank(axis=1, pct=True).to_numpy()
S = {"B lean": V["B_ttp"] - V["B_ls"], "B size": V["B_ttp"] - V["B_tta"], "B -ls": -V["B_ls"], "B -tta": -V["B_tta"], "B ttp": V["B_ttp"], "G lean": V["G_ttp"] - V["G_ls"], "G size": V["G_ttp"] - V["G_tta"], "G -ls": -V["G_ls"], "G ttp": V["G_ttp"],
     "B ttp - G ls": V["B_ttp"] - V["G_ls"], "G ttp - B ls": V["G_ttp"] - V["B_ls"], "7-day price": lp - lp.shift(7), "30-day price": lp - lp.shift(30)}
def bk(sig, h=3, c=.2):
    q = rk(sig); lo, hi = q > 1 - c, q <= c; W = lo / np.maximum(lo.sum(1, keepdims=True), 1) / 2 - hi / np.maximum(hi.sum(1, keepdims=True), 1) / 2; W[np.isfinite(q).sum(1) < 20] = 0; return pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy()
def combo(names): return sum(rk(S[k].rolling(3, min_periods=1).mean()) for k in names)
if __name__ == "__main__":
    out = {}
    T = {k: S[k].rolling(3, min_periods=1).mean() for k in S} | {"live: B+G lean": combo(["B lean", "G lean"]), "B+G size": combo(["B size", "G size"]), "B+G lean+size": combo(["B lean", "G lean", "B size", "G size"]), "B ttp+G lean": combo(["B ttp", "G lean"])}
    r7 = rk(lp - lp.shift(7)); r1 = rk(lp - lp.shift(1))
    for k, s in T.items():
        x, tn = acct(bk(s), ret, net, al, side, .001); x = pd.Series(x, d[:n])["2023-12":]; h = x.groupby(pd.PeriodIndex(x.index, freq="2Q")).apply(lambda v: v.mean() / v.std() * 365 ** .5); q = pd.DataFrame(rk(s)); c = pd.Series([q.iloc[t].corr(pd.Series(r7[t])) for t in range(0, n, 5)], d[:n:5])
        z = st(x); out[k] = dict(cagr=z["cagr"], sr=z["sr"], dd=z["dd"]) | {str(a): b for a, b in h.items()} | {"corr 7d price 24": c["2024"].mean(), "25H2-26": c["2025-07":].mean()}
    print(pd.DataFrame(out).T.round(2).to_string())
