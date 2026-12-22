from pick import *
O = pd.read_parquet(ME / "data/pick.parquet"); O["small_updn"], O["all_updn"] = O.small_up30 - O.small_dn30, O.all_up30 - O.all_dn30
U = P.uni(100).astype(float); MK = -U.div(U.sum(axis=1), axis=0)                       # equal-weight short of the top 100, known the day before
MJ = pd.DataFrame(0., P.idx, P.cols); MJ["binance:BTCUSDT"] = MJ["binance:ETHUSDT"] = -.5
def base(k, N, H): r = wide(P, O, O[k].to_numpy()).rank(axis=1, ascending=False); a = (r <= N).astype(float); return hold(a.div(a.sum(axis=1).clip(lower=1), axis=0), H)
hi = np.where(P.side > 8e-4, 5e-3, P.side); C = {}
if __name__ == "__main__":
    for sl in ("small", "all"):
        for k in ("up30", "up100", "mean", "updn"):
            for N in (10, 30):
                for H in (7, 14, 28):
                    A = base(f"{sl}_{k}", N, H); C[f"{sl} {k} N{N} H{H}"] = A
                    log("pick", f"{sl} {k} N{N} H{H} vs top 100", pnl(P, A + MK))
    Z = sum(C.values()) / len(C); Z.astype(np.float32).to_parquet(ME / "data/T_pick.parquet")
    for nm, X in (("vs top 100", Z + MK), ("vs BTC+ETH", Z + MJ), ("long only", Z)):
        x = pnl(P, X); log("pick", f"AVERAGE of 48, {nm}", x); log("pick", "   2x costs", pnl(P, X, 2)); s = P.side; P.side = hi; log("pick", "   0.5% a side on alts", pnl(P, X)); P.side = s; log("pick", "   1 day late", pnl(P, X, lag=2))
    w = Z.shift(1).fillna(0)["2022":]; c = (w * P.net["2022":]); q = c.sum().sort_values(); print("coins", (q != 0).sum(), "best", q.tail(8).round(2).to_dict(), "sum", q.sum().round(2)); d = c.stack().sort_values(); print("best coin-days", d.tail(5).round(3).to_dict()); print("biggest daily returns held", P.ret["2022":].where(w > 1e-3).stack().nlargest(6).round(2).to_dict())
    for n in (5, 20): X = Z.copy(); X[q.index[-n:]] = 0; log("pick", f"without {n} best coins", pnl(P, X + MK.mul(X.sum(axis=1), axis=0)))
