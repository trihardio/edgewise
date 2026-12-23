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
# hindsight about ideas: 14 families of pure noise shaped like the real ones, the best three kept after the fact
use = allg + ["fx"]; Z = {g: chain(F2, F1, [g])[0] for g in use}; Z = pd.DataFrame({g: z[z.ne(0).cumsum() > 0] for g, z in Z.items()}).dropna(how="all"); print("each family alone", {g: (z.dropna().index[0].year, round(sr(z.dropna()), 2)) for g, z in Z.items()})
def join(d): n = d.notna().sum(axis=1).clip(lower=1); return d.sum(axis=1) / np.sqrt(n)
real = sr(join(Z[["exports", "gas", "leads"]])); rng = np.random.default_rng(3); base = (Z - Z.mean()) / Z.std(); A = {g: base[g].dropna() for g in use}; out = []
for b in range(3000):
    pool = use + list(rng.choice(use, 4, replace=False)); c = {}
    for j, g in enumerate(pool):
        a = A[g].to_numpy(); n = len(a); st_ = rng.integers(0, n, n // 63 + 1); x = a[(st_[:, None] + np.arange(63)).ravel()[:n] % n]; c[j] = pd.Series(x, A[g].index)
    top = sorted(c, key=lambda j: -c[j].mean() / c[j].std())[:3]; out.append(sr(join(pd.DataFrame({j: c[j] for j in top}))))
out = np.array(out); print("three real families together", round(real, 2), "| best three of", len(use) + 4, "noise families: median", round(np.median(out), 2), "95%", round(np.percentile(out, 95), 2), "99%", round(np.percentile(out, 99), 2), "share as good", (out >= real).mean())
