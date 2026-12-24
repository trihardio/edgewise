"""data/facts -> data/events.parquet: one row a report with what it said that evening, against the same season a year before (prior-year column of the
same filing, so both numbers are on one basis). `t` = last session dated on or before the upload; the fill is t+1 open."""
import glob, pathlib, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; NP = ME.parents[1] / "round20/idx_improve/data/np"
FLOW = dict(np="ProfitLossAttributableToParentEntity", pbt="ProfitLossBeforeIncomeTax", sales="SalesAndRevenue", gp="GrossProfit", cfo="NetCashFlowsReceivedFromUsedInOperatingActivities",
            capex="PaymentsForAcquisitionOfPropertyPlantAndEquipment", fx="GainsLossesOnChangesInForeignExchangeRates", oi="OtherIncome", ga="GeneralAndAdministrativeExpenses", sell="SellingExpenses",
            fin="InterestAndFinanceCosts", rec="ReceiptsFromCustomers", divp="DividendsPaidFromFinancingActivities", eps="BasicEarningsLossPerShareFromContinuingOperations")
STOCK = dict(assets="Assets", liab="Liabilities", eqty="EquityAttributableToEquityOwnersOfParentEntity", ca="CurrentAssets", cl="CurrentLiabilities", ar="TradeReceivablesThirdParties", inv="CurrentInventories", cash="CashAndCashEquivalents")
TEXT = dict(cur="DescriptionOfPresentationCurrency", board="TypeOfBoardOnWhichTheEntityIsListed", audit="TypeOfReportOnFinancialStatements", sector="Sector", rate="ConversionRateAtReportingDateIfPresentationCurrencyIsOtherThanRupiah", kind="EntityMainIndustry")
PER = {"tw1": 1, "tw2": 2, "tw3": 3, "audit": 4}


def load():
    want = {**{v: k for k, v in FLOW.items()}, **{v: k for k, v in STOCK.items()}, **{v: k for k, v in TEXT.items()}}; out = []
    for f in sorted(glob.glob(str(D / "facts/*.parquet"))):
        x = pd.read_parquet(f, filters=[("tag", "in", list(want))]); x = x.astype({"tag": str, "ctx": str, "code": str, "per": str, "year": int}); out.append(x)
    x = pd.concat(out); x["k"] = x.tag.map(want); sfx = {"CurrentYearDuration": "", "PriorYearDuration": "_ly", "CurrentYearInstant": "", "PriorEndYearInstant": "_ye"}
    x = x[x.ctx.isin(sfx)]; x["k"] = x.k + x.ctx.map(sfx); x = x.drop_duplicates(["code", "year", "per", "k"])
    w = x.pivot(index=["code", "year", "per"], columns="k", values="val"); w.columns.name = None
    for c in w.columns:
        if c not in TEXT or c == "rate": w[c] = pd.to_numeric(w[c], errors="coerce")
    return w.reset_index()


def b(a, c): return (a - c) / (a.abs() + c.abs())                    # growth bounded to -1..+1, also across a loss


def quoted():
    """Quoted price. Round 20's folder lost it: R.npy and r.npy are one file on this disk, so R.npy there holds returns."""
    z = np.load(ME.parents[1] / "round19/ml_idx/data/px.npz"); ix = pd.DatetimeIndex(z["idx"]); i0 = ix.searchsorted(pd.Timestamp("2006-01-01")); U = z["U"]; col = np.where(U[i0:].any(0))[0]
    assert (z["cols"][col] == np.load(NP / "cols.npy")).all() and len(ix) - i0 == len(np.load(NP / "idx.npy"))
    R = np.ascontiguousarray(z["R"][i0:][:, col].astype("float32")); np.save(D / "quoted.npy", R); return R


def main():
    w = load(); l = pd.read_parquet(D / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"].sort_values("time").drop_duplicates(["code", "year", "per"], keep="last")
    w = w.merge(l[["code", "year", "per", "time"]], how="left"); w["p"] = w.per.map(PER); w["q"] = w.year * 4 + w.p - 1; w = w.sort_values(["code", "q"]).reset_index(drop=True)
    w["pe"] = pd.to_datetime(w.year.astype(str) + w.p.map({1: "-03-31", 2: "-06-30", 3: "-09-30", 4: "-12-31"}))
    usd = w.cur.fillna("").str.contains("USD"); w["fxr"] = np.where(usd, w.rate.where(w.rate > 5000, 15500.), 1.)
    P = w.set_index(["code", "q"]); prev = P.reindex(pd.MultiIndex.from_arrays([w.code, w.q - 1])).reset_index(drop=True)
    ok = (prev.cur.fillna("x").to_numpy() == w.cur.fillna("y").to_numpy()) & (prev.time.to_numpy() <= w.time.to_numpy())     # the quarter before must have been on file already
    for k in ("np", "pbt", "sales", "gp", "cfo", "fx", "oi", "ga", "sell", "fin", "rec", "capex"):
        for s in ("", "_ly"):
            c = k + s
            if c not in w: w[c] = np.nan
            if c not in prev: prev[c] = np.nan
        z = k in ("fx", "oi", "capex", "fin", "sell")                                                # a missing optional line means zero
        for s in ("", "_ly"):
            now, bef = w[k + s], prev[k + s]
            if z: now, bef = now.fillna(0), bef.fillna(0)
            w["q_" + k + s] = np.where(w.p == 1, now, np.where(ok, now - bef, np.nan))
    e = w; sc = e.eqty.where(e.eqty > 0); A = e.assets.where(e.assets > 0)
    e["shares"] = (e.np / e.eps).where((e.eps.abs() > 1e-6)); e["shares"] = e.groupby("code").shares.transform(lambda s: s.where(s > 0).rolling(5, min_periods=1).median())
    e["d_np"] = e.q_np - e.q_np_ly; e["g_np"] = b(e.q_np, e.q_np_ly); e["g_ytd"] = b(e.np, e.np_ly); e["sue_a"] = e.d_np / A; e["sue_e"] = e.d_np / sc
    h = e.groupby("code").d_np; e["sue_s"] = e.d_np / h.transform(lambda s: s.shift(1).rolling(8, min_periods=3).std())
    e["g_sales"] = b(e.q_sales, e.q_sales_ly); e["g_pbt"] = b(e.q_pbt, e.q_pbt_ly); G = e.groupby("code"); con = (e.q - G.q.shift(1)) == 1
    e["accel"] = (e.g_np - G.g_np.shift(1)).where(con); e["g_np1"] = G.g_np.shift(1).where(con); e["seq"] = b(e.q_np, G.q_np.shift(1).where(con))
    e["gm"] = e.q_gp / e.q_sales.where(e.q_sales > 0); e["d_gm"] = (e.gm - e.q_gp_ly / e.q_sales_ly.where(e.q_sales_ly > 0)).clip(-1, 1)
    e["om"] = e.q_pbt / e.q_sales.where(e.q_sales > 0); e["d_om"] = (e.om - e.q_pbt_ly / e.q_sales_ly.where(e.q_sales_ly > 0)).clip(-1, 1)
    e["acc"] = (e.cfo - e.np) / A; e["d_cfo"] = (e.q_cfo - e.q_cfo_ly) / A; e["cfo_a"] = e.q_cfo / A; e["g_cfo"] = b(e.q_cfo, e.q_cfo_ly); e["g_rec"] = b(e.q_rec, e.q_rec_ly)
    core = e.q_pbt - e.q_fx - e.q_oi; corel = e.q_pbt_ly - e.q_fx_ly - e.q_oi_ly; e["g_core"] = b(core, corel); e["sue_core"] = (core - corel) / A
    e["turn"] = ((e.q_np > 0) & (e.q_np_ly <= 0)).astype(float).where(e.q_np.notna() & e.q_np_ly.notna()); e["roe"] = 4 * e.q_np / sc
    e["d_lev"] = (e.liab / A - e.liab_ye / e.assets_ye); e["lev"] = e.liab / A; e["d_ar"] = (e.ar - e.ar_ye) / A; e["d_inv"] = (e.inv - e.inv_ye) / A; e["d_cash"] = (e.cash - e.cash_ye) / A
    q = [G[c].shift(i).where((e.q - G.q.shift(i)) == i) for c in ("q_np",) for i in range(4)]; e["ttm"] = sum(q)
    e["late"] = (e.time - e.pe).dt.total_seconds() / 86400; last = e.groupby(["code", "p"]); e["d_late"] = e.late - last.late.shift(1)
    e["hour"] = e.time.dt.hour; e["aud"] = e.audit.fillna("").str.contains("Audited|Limited").astype(float); e["watch"] = e.board.fillna("").str.contains("Watch").astype(float)
    # the market side
    idx = pd.DatetimeIndex(np.load(NP / "idx.npy")); col = {c[4:]: i for i, c in enumerate(np.load(NP / "cols.npy"))}; e = e[e.code.isin(col)].reset_index(drop=True); e["j"] = e.code.map(col)
    e["t"] = idx.searchsorted(e.time.dt.normalize().to_numpy(), side="right") - 1; e = e[e.t < len(idx) - 2].reset_index(drop=True); t, j = e.t.to_numpy(), e.j.to_numpy(); L = lambda n: np.load(NP / f"{n}.npy", mmap_mode="r")
    C, O, v, r = L("C"), L("O"), L("v20"), L("r"); R = quoted(); e["v20"] = v[t, j]; e["px"] = R[t, j]; mc = e.shares * e.px; e["mcap"] = mc
    for k in ("ttm", "d_np"): e[k + "_p"] = (e[k] * e.fxr / mc).clip(-1, 1)
    e["q4_p"] = (4 * e.q_np * e.fxr / mc).clip(-1, 1); e["bm"] = (e.eqty * e.fxr / mc).clip(0, 20); e["sue_p"] = e.d_np_p
    for n in ("hi", "rsm", "r5", "m252", "vol60", "ma50", "ma200"): e[n] = L(n)[t, j]
    e["m20"] = C[t, j] / C[t - 20, j] - 1; e["m60"] = C[t, j] / C[t - 60, j] - 1; e["up200"] = C[t, j] / e.ma200 - 1
    U = (np.nan_to_num(v[:]) >= 1e9); T = len(idx); X = np.where(U, np.clip(np.nan_to_num(r[:]), -.35, .35), 0).sum(1) / np.maximum(U.sum(1), 1); ew = np.cumprod(1 + np.r_[0, X[1:]]); np.save(D / "ew.npy", ew)
    o1 = np.asarray(O[np.minimum(t + 1, T - 1), j], float)
    e["gap"] = o1 / C[t, j] - 1; e["d1"] = C[np.minimum(t + 1, T - 1), j] / C[t, j] - 1
    for h in (1, 5, 10, 20, 40, 60, 120):
        a = np.minimum(t + h, T - 1); full = t + h < T; f = C[a, j] / o1 - 1; e[f"f{h}"] = np.where(full & (o1 > 0), f, np.nan); e[f"x{h}"] = np.where(full & (o1 > 0), f - (ew[a] / ew[t] - 1), np.nan)
    e.to_parquet(D / "events.tmp"); (D / "events.tmp").rename(D / "events.parquet"); z = e[e.v20 >= 1e9]
    print(len(e), "liquid", len(z), z.groupby("year").size().to_dict()); print(z[["q_np", "q_np_ly", "g_np", "d_om", "sue_s", "ttm_p", "mcap", "d_late", "x20"]].notna().mean().round(2).to_dict()); print("prior column against last year's own filing:")
    y = e.set_index(["code", "q"]).np; y = y[~y.index.duplicated()]; o = y.reindex(pd.MultiIndex.from_arrays([e.code, e.q - 4])).to_numpy(); d = (e.np_ly - o).abs() / np.abs(o); print("  same within 5%:", round((d < .05).sum() / d.notna().sum(), 3), "n", int(d.notna().sum()))


if __name__ == "__main__": main()
