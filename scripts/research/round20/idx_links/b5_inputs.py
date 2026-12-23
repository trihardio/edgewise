"""Suppliers and customers: do slow moves in input and output prices (crops, energy, metals, rupiah, China) say which Indonesian industries earn more over the next quarter? Coefficients from earlier years only."""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20")); idx, U = p["idx"], p["U"]; T, N = U.shape; sub = np.load(D / "sub.npy")
def drv(t):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_").replace("^", "_") + ".parquet")).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); d = d[d > 0]; return np.log(d.reindex(d.index.union(idx)).ffill(limit=7).reindex(idx))
fx = pd.read_csv(R19 / "idx52w/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); fx.index = pd.to_datetime(fx.index).astype("datetime64[ns]"); usd = np.log((fx.IDR / fx.USD).dropna()); usd = usd.reindex(usd.index.union(idx)).ffill(limit=7).reindex(idx)
X = pd.DataFrame({t: drv(t) for t in "ZL=F ZW=F ZC=F ZM=F SB=F CC=F KC=F BZ=F NG=F HG=F GC=F 1088.HK VALE 2445.KL FXI DX-Y.NYB ^TNX".split()} | {"IDR": usd}); lg = np.log(p["Cf"]); n = 0
inds = [s for s in np.unique(sub) if s not in ("?", "") and (sub == s).sum() >= 3]; J = {s: np.where(sub == s)[0] for s in inds}
for w in (60, 120):
    Z = X - X.shift(w); Z = (Z / Z.rolling(750, min_periods=250).std()).clip(-3, 3).fillna(0).to_numpy()
    for h in (20, 60):
        f = exc(p, np.clip(fwd(p, h), -.6, 1)); Y = np.column_stack([np.where((U[:, J[s]]).sum(1) >= 2, np.nanmean(np.where(U[:, J[s]], f[:, J[s]], np.nan), 1), np.nan) for s in inds]); past = np.column_stack([np.nanmean(np.where(U[:, J[s]], np.vstack([np.full((w, len(J[s])), np.nan), lg[w:, J[s]] - lg[:-w, J[s]]]), np.nan), 1) for s in inds]); P = np.full(Y.shape, np.nan); n += 1
        for y in range(2011, 2027):
            a, b = idx.searchsorted(pd.Timestamp(f"{y}-01-01")), idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")); e = a - h - 1; tr = np.arange(260, e, 5)
            for i in range(len(inds)):
                o = tr[np.isfinite(Y[tr, i])]
                if len(o) < 200: continue
                A = Z[o]; P[a:b, i] = Z[a:b] @ np.linalg.solve(A.T @ A + 300 * np.eye(A.shape[1]), A.T @ (Y[o, i] - Y[o, i].mean()))
        d = np.arange(0, T, h); R = pd.DataFrame(np.where(np.isfinite(Y), P, np.nan)[d]).rank(axis=1, pct=True).to_numpy(); yd = Y[d]; ok = np.isfinite(R).sum(1) >= 12; tp, bt = np.nanmean(np.where(R > .8, yd, np.nan), 1)[ok], np.nanmean(np.where(R <= .2, yd, np.nan), 1)[ok]; yy = idx.year[d][ok]; R2 = pd.DataFrame(np.where(np.isfinite(Y) & np.isfinite(P), past, np.nan)[d]).rank(axis=1, pct=True).to_numpy(); mo = np.nanmean(np.where(R2 > .8, yd, np.nan), 1)[ok]
        print(f"w{w} h{h} periods {ok.sum()} top fifth {100 * np.nanmean(tp):+.2f}% t {np.nanmean(tp) / np.nanstd(tp) * len(tp) ** .5:+.1f} bottom {100 * np.nanmean(bt):+.2f}% | control industry momentum {100 * np.nanmean(mo):+.2f}% | by year", (100 * pd.Series(tp, yy).groupby(level=0).mean()).round(1).to_dict(), flush=True)
log("b5_inputs", n, "slow input and output prices to industries")
