"""Binance book depth (first 14 minutes of sampled days): resting bids against offers, and how deep the book is for the coin's volume. Used from the NEXT day's open on."""
from base import *
P = Pan("2023-01-01"); x = pd.concat([pd.read_parquet(f).assign(day=pd.Timestamp(f.stem)) for f in sorted((D / "bd").glob("*.parquet")) if pd.read_parquet(f, columns=None).shape[0]])
days = sorted(x.day.unique()); print("dates", len(days), days[0].date(), days[-1].date(), "coins", x.sym.nunique(), "snaps", x.snaps.median(), "first after 00:20", round(float((x["first"] > "00:20").mean()), 3))
if __name__ == "__main__": print(x.groupby(x.day.dt.year)[["b1", "a1", "b5", "a5"]].median().round(0).to_string(), "\nzero or missing", x[["b1", "a1", "b5", "a5"]].isna().sum().to_dict(), (x[["b1", "a1", "b5", "a5"]] <= 0).sum().to_dict())
pv = lambda c: x.pivot_table(index="day", columns="sym", values=c, aggfunc="last").astype(float).reindex(columns=P.cols)
def ff(df, lim=9): y = df.copy(); y.index = y.index + pd.Timedelta(days=1); return y.reindex(P.idx).ffill(limit=lim).to_numpy()      # known during day d, used from d+1
B, A = {k: pv(f"b{k}") for k in (1, 2, 3, 5)}, {k: pv(f"a{k}") for k in (1, 2, 3, 5)}; med = pd.DataFrame(P.med1, P.idx, P.cols).reindex(pd.DatetimeIndex(days)); F = {}
im = {k: np.log(B[k].where(B[k] > 0) / A[k].where(A[k] > 0)) for k in B}; far = np.log((B[5] - B[1]).where(lambda v: v > 0) / (A[5] - A[1]).where(lambda v: v > 0)); dp = {k: np.log((B[k] + A[k]).where(lambda v: v > 0) / med.where(med > 0)) for k in B}
for k in (1, 2, 5): F[f"imb{k}"] = ff(im[k]); F[f"imb{k}_avg5"] = ff(im[k].rolling(5, min_periods=2).mean()); F[f"deep{k}"] = ff(dp[k]); F[f"deep{k}_avg5"] = ff(dp[k].rolling(5, min_periods=2).mean())
F["far"] = ff(far); F["far_avg5"] = ff(far.rolling(5, min_periods=2).mean()); F["imb5_chg"] = ff(im[5] - im[5].shift(1).rolling(8, min_periods=3).mean()); F["deep5_chg"] = ff(dp[5] - dp[5].shift(1).rolling(8, min_periods=3).mean()); F["shape"] = ff(np.log((B[1] + A[1]) / (B[5] + A[5])))
F["rawdepth_chg"] = ff(np.log((B[5] + A[5])) - np.log((B[5] + A[5])).shift(1).rolling(8, min_periods=3).mean())
if __name__ == "__main__":
    end = days[-1] + pd.Timedelta(days=8); m = P.idx <= end
    for k in ("idx", "ret", "fp", "net"): setattr(P, k, getattr(P, k)[m])
    F = {k: v[m] for k, v in F.items()}; P0 = Pan("2023-01-01"); U = {"100": P0.uni(100)[m], "50": P0.uni(50)[m]}
    sweep(P, "book_depth", F, U, Hs=(1, 7, 14, 28), a="2023-02-15")
