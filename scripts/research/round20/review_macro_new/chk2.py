"""Commodity ideas only, failures included, no currencies: what a choice each January from all of them earned."""
from roll import *
# B
FX = {"fx_macro_xs", "fx_macro_slow", "fx_policy2", "fx_carryhike_stress", "fx_tot", "fx_rolling_grid", "fx_rolling", "idr"}; SK = ("own_trend", "price_trend", "always", "rolling", "spot_moves", "2x_costs", "no_carry", "mean_of_all_+", "sales_only", "sales_sign", "longs", "shorts", "beef_and_pork", "less_its_trend", "phys_book")
GRP = {"ng_fund": "gas", "ng_comp": "gas", "ng_instr": "gas", "ng_money": "gas", "gas_gfs": "gas", "gas_shares": "gas", "lead_shares": "leads", "export_sales": "exports", "crop_drought": "crops", "crop_weather": "crops", "enso": "crops", "weather_premium": "crops", "wasde_table": "crops", "river": "crops", "cold_storage": "meat", "cattle_on_feed": "meat", "central_bank": "rates", "country_etf": "rates", "shipping": "ship", "bdry_trend": "ship", "petroleum": "oil", "lme_stocks": "lme"}
def fam(dr):
    o = {}
    for f in sorted((LD / dr).glob("*.parquet")):
        a = next((g for g in GRP if f.stem.startswith(g + "_")), None)
        if a is None or any(k in f.stem.replace("fx_rolling_grid", "") for k in SK): continue
        o[a, f.stem[len(a) + 1:]] = pd.read_parquet(f).ret
    d = pd.DataFrame(o); d.index = pd.to_datetime(d.index).astype("datetime64[ns]"); return d[d.index.dayofweek < 5]["1994":]
#Y1, Y2 = fam("Y"), fam("Y2"); com = [c for c in Y1 if c in Y2]; Y1, Y2 = Y1[com], Y2[com]; print("B versions without currencies", len(com), {a: sum(c[0] == a for c in com) for a in {c[0] for c in com}})
FXG = {"fx_rolling_grid": "fx"}
def chain(J, Y, use, top=None, wt=False, first=1998):
    """Each January: every group keeps its best third (positive, judged on J), equal vol inside; then groups equal, weighted by past Sharpe, or only the best `top` groups so far."""
    out = []; pk = {}
    cg = {c: GRP.get(c[0]) or FXG.get(c[0]) for c in Y}
    for a in range(first, 2027):
        past = J[:f"{a-1}-12-28"]; past = past.loc[:, past.count() >= 700]; sc = past.apply(sr); vv = past.std(); L = {}
        for g in use:
            k = [c for c in past if cg[c] == g]; q = sc[k] if k else pd.Series(dtype=float); q = q[q > 0]
            if len(q): q = q.nlargest(max(1, int(np.ceil(len(k) / 3)))).index; z = (Y[q] / vv[q]).mean(axis=1); h = (J[q] / vv[q]).mean(axis=1)[:f"{a-1}-12-28"]; L[g] = (z[z.index.year == a].fillna(0) / h.std(), max(sr(h.dropna()), 0))
        if top: L = dict(sorted(L.items(), key=lambda kv: -kv[1][1])[:top])
        pk[a] = list(L); w = {g: (v[1] if wt else 1.) for g, v in L.items()}; W = np.sqrt(sum(x * x for x in w.values())) or 1
        out.append(sum(L[g][0] * w[g] for g in L) / W if L else pd.Series(0., Y.index[Y.index.year == a]))
    return pd.concat(out), pk
GRP2 = dict(GRP); GRP["fx_rolling_grid"] = "fx"; F1, F2 = fam("Y"), fam("Y2"); com = [c for c in F1 if c in F2]; F1, F2 = F1[com], F2[com]
allg = sorted(set(GRP2.values())); print(len(com), allg)
for nm, use in {"everything, currencies in (lab's 0.87 check)": allg + ["fx"], "currencies out": allg, "currencies and rates out": [g for g in allg if g != "rates"], "only the book's three groups": ["exports", "gas", "leads"], "without those three": [g for g in allg if g not in ("exports", "gas", "leads")]}.items():
    for tag, kw in {"equal": {}, "by past Sharpe": dict(wt=True), "best 3 groups": dict(top=3)}.items():
        a, pk = chain(F2, F1, use, **kw); b, _ = chain(F2, F2, use, **kw); yr = a.groupby(a.index.year).sum()
        print(f"{nm:46s}{tag:15s}", " ".join(f"{x:5.2f}" for x in (sr(a), sr(a["2008":]), sr(a[:"2009"]), sr(a["2010":]), sr(a["2015":]), sr(b), sr(b["2008":]), sr(a[a.index.year != yr.idxmax()]))), pk[2005] if tag == "best 3 groups" else "", pk[2015] if tag == "best 3 groups" else "")
print("columns: 98-26, 08-26, 98-09, 10-26, 15-26, 2x 98-26, 2x 08-26, without best year")
