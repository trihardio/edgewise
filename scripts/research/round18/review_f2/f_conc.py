"""Concentration, groups (hand-made list, general knowledge, unverified), market link, and how long a paper test needs."""
from lib import *
m = prep(panel()); T = clean(m, tables()); S = score(m, *profits(m, T)); o = {}; W = dict(design=W1, sealed=W2)
G = dict(Astra="ASII UNTR AALI ASGR AUTO", Salim="INDF ICBP LSIP SIMP", SinarMas="INKP TKIM BSDE SMAR DMAS GEMS", Adaro="ADRO AADI ADMR", MNC="BMTR MNCN", Bakrie="BUMI ENRG VIVA", Barito="PTRO", Panin="PNIN CFIN PANR", Danamon="BDMN ADMF", Lippo="LPKR LPPF SILO", Triputra="TAPG DSNG",
    State="PTBA TINS ELSA PGAS TUGU BBTN BRIS PTPP JSMR KRAS", MAP="MAPI MAPA"); g = {c: k for k, v in G.items() for c in v.split()}
sec = T.sort_values("m").drop_duplicates("code", keep="last").set_index("code").sec
for w, (a, b) in W.items():
    t = pd.read_csv(HERE / f"out/{w}_trades.csv"); pl = (t.ret * t.cost).groupby(t.code).sum().sort_values(ascending=False); tot = pl.sum(); q = pd.read_parquet(HERE / f"out/{w}_weights.parquet").fillna(0)
    o[w] = dict(names=len(pl), top=[(c, round(100 * v / tot, 1)) for c, v in pl.head(10).items()], top5_share=round(100 * pl.head(5).sum() / tot), top10_share=round(100 * pl.head(10).sum() / tot))
    for k in (5, 10): e, _ = book(m, S, a, b, skip=set(pl.index[:k])); o[w][f"without_best_{k}"] = st(e) | dict(years=years(e))
    x = q.max(); o[w]["max_name_weight"] = [x.idxmax(), round(100 * x.max(), 1), str(q[x.idxmax()].idxmax())[:10]]
    z = q.T.groupby(lambda c: g.get(c, "none")).sum().T.drop(columns="none"); y = z.max(); o[w]["max_group_weight"] = [y.idxmax(), round(100 * y.max(), 1), str(z[y.idxmax()].idxmax())[:10]]; o[w]["group_mean_weight"] = (100 * z.mean()).round(1).sort_values(ascending=False).head(4).to_dict()
    z = q.T.groupby(lambda c: sec.get(c, "?")).sum().T; y = z.max(); o[w]["max_subsector_weight"] = [y.idxmax(), round(100 * y.max(), 1)]; o[w]["subsector_mean"] = (100 * z.mean()).round(1).sort_values(ascending=False).head(3).to_dict()
    gp = (t.ret * t.cost).groupby(t.code.map(g).fillna("none")).sum().sort_values(ascending=False); o[w]["group_profit_share"] = (100 * gp / tot).round(1).head(4).to_dict()
R = pd.concat([pd.read_csv(HERE / f"out/{w}_eq.csv", index_col=0, parse_dates=True)["eq"].pct_change().dropna() for w in W]); n = R[R.index.year != 2025]; o["all_years"] = st((1 + R).cumprod()); o["without_2025"] = st((1 + n).cumprod())
n = R[(R.index.year != 2025) & (R.index >= "2022-05-01")]; o["2022_05_on_without_2025"] = st((1 + n).cumprod())
X = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", usecols=["time", "close"]); X.index = pd.to_datetime(X.time).dt.tz_convert(None).dt.normalize(); X = X.close.pct_change()
U = m["TR"].ffill().pct_change().where(S.reindex(range(len(m["TR"]))).ffill().shift(1).notna().to_numpy()).mean(axis=1).reindex(R.index)
hi = pd.concat([book(m, score(m, *profits(m, T), use=("hi",)), a, b)[0].pct_change().dropna() for a, b in W.values()])
for nm, v in dict(IHSG=X.reindex(R.index).fillna(0), universe=U).items(): be = np.polyfit(v, R, 1); o[f"beta_{nm}"] = round(be[0], 2); o[f"alpha_{nm}_pct_yr"] = round(be[1] * 24500, 1)
M = lambda r: (1 + r).groupby(r.index.to_period("M")).prod() - 1
for nm, d in dict(zero=M(R), universe=M(R) - M(U), year_high_book=M(R) - M(hi)).items(): k = d.mean() / d.std(); o[f"months_to_prove_vs_{nm}"] = dict(mean_pct=round(100 * d.mean(), 2), sd_pct=round(100 * d.std(), 2), t=round(k * len(d) ** .5, 2), months_80pct_power=round((2.49 / k) ** 2), months_at_half_edge=round((4.97 / k) ** 2))
save("concentration", o); print(json.dumps(o, default=float)[:3900])
