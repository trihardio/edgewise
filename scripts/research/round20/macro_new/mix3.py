"""Everything together, third version: export sales, meat stocks and gas shares added; also a run where the past is judged at twice the costs, so dear rules drop out."""
import mix as M; from mix import *
M.BET.update(fx="fx_rolling_grid", ship="shipping bdry_trend", leads="lead_shares", gas=M.BET["gas"] + " gas_shares", exports="export_sales", meat="cold_storage cattle_on_feed", lme="lme_stocks"); M.FAM.clear(); M.FAM.update({f: k for k, v in M.BET.items() for f in v.split()})
M.SKIP = M.SKIP[:2] + ("rolling_", "own_trend", "export_sales_price_trend", "export_sales_mean_of_all_+", "export_sales_only", "export_sales_sign", "export_sales_longs", "export_sales_shorts", "beef_and_pork", "BUTTER", "CHEESE", "_OJ_")
if __name__ == "__main__":
    M.SKIP = tuple(s for s in M.SKIP if s != "rolling_") + ("rolling_best", "rolling_all", "rolling_top")
    Y = M.load("Y"); Y = Y[Y.index.dayofweek < 5]["1996":]; Y2 = M.load("Y2").reindex(Y.index); miss = set(Y) - set(Y2); print(Y.shape, "missing at 2x", len(miss), list(miss)[:3], pd.Series([c[0] for c in Y]).value_counts().to_dict()); Y2 = Y2.reindex(columns=Y.columns)
    f = lambda y: [B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), B.sr(y["2023":])]; ix = "chain 04-09 10-17 18-26 23-26 2xcost noBest".split(); nb = lambda y: B.sr(y[y.index.year != y.groupby(y.index.year).sum().idxmax()])
    for nm, ch in (("judged at real costs", Y), ("judged at 2x costs", Y2)):
        O, W = M.run(ch, Y); O2, _ = M.run(ch, Y2); m, pick = M.meta(O); m2 = pd.concat([O2.loc[O2.index.year == a, p] for a, p in pick.items()]); print("==", nm); print(pd.DataFrame({k: f(O[k]) + [B.sr(O2[k]), nb(O[k])] for k in O} | {"PROCEDURE CHOSEN": f(m) + [B.sr(m2), nb(m)]}, index=ix).round(2).T.to_string()); print("picked", sorted(set(pick.values())), "weights 2008 2015 2026", [W[pick[a].split(",")[0], a] for a in (2008, 2015, 2026)])
        r, D = {}, {}
        for k in sorted({c[0] for c in Y}): o, _ = M.run(ch.loc[:, [k]], Y.loc[:, [k]]); o2, _ = M.run(ch.loc[:, [k]], Y2.loc[:, [k]]); D[k] = o["positive"]; r[k] = f(o["positive"]) + [B.sr(o2["positive"]), nb(o["positive"])]
        print(pd.DataFrame(r, index=ix).round(2).T.to_string()); t = "1x" if ch is Y else "2x"; O.to_parquet(net.D / f"mix3_{t}.parquet"); pd.DataFrame(D).to_parquet(net.D / f"mix3_bets_{t}.parquet"); m.rename("ret").to_frame().to_parquet(net.D / f"mix3_meta_{t}.parquet")
    print(pd.DataFrame(D).corr().round(2).to_string())
