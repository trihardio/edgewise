"""Since April 2024 the lab earns fund returns. Same positions on the exchange's own front prices, roll jumps replaced by the move of a contract still listed. Then sameness and trade count."""
from my import *
x, d = pd.read_parquet(M19 / "x_front.parquet"), pd.read_parquet(M19 / "x_def.parquet"); B, r = families("lab"); X = mix(B, r); q = r.copy(); n = {}
for c in N:
    a, b = x[c].dropna().pct_change(fill_method=None), d[c].dropna().pct_change(fill_method=None); b = b.reindex(a.index); g = (a - b).abs(); lim = 4 * g.rolling(60, min_periods=15).median().shift(1); j = (g > lim) & (g > .01) & b.notna(); n[c] = (int(j["2024-04":].sum()), str(d[c].dropna().index[0])[:7]); f = a.where(~j, b).reindex(r.index).fillna(0); q.loc["2024-04-01":, c] = f["2024-04-01":]
print("days repaired since April 2024, first day of the later contract", n)
wk = lambda z: (1 + z).resample("W").prod() - 1
print("weekly corr fund against front", {c: round(float(wk(r[c]["2024-04":]).corr(wk(q[c]["2024-04":]))), 2) for c in N}); print("front minus fund, % a year", {c: round(25200 * float((q[c] - r[c])["2024-04":].mean()), 1) for c in N})
S = size_const(r)
for nm, G in (("11", N), ("9", [c for c in N if c not in ("HEATOIL", "GASOILINE")])):
    W = scale(X[G], r[G]).reindex(columns=N).fillna(0); o = []
    for K_ in range(30000, 65000, 5000):
        for bd in (.5, .6, .75, 1.): h = contracts(W, S, K_, bd); o.append([sh(dollars(h, S, z, K_)[0]["2024-04":]) for z in (r, q)])
    print(nm, "goods, since April 2024, 28 runs mean Sharpe: funds, fronts", np.mean(o, axis=0).round(2))
L = pd.read_parquet(H.parent / "commodities_2/data/small_40k.parquet").ret["2005":]
for nm, p in (("round 22 no curve", "picks_commodities/returns_west_mix_no_curve.csv"), ("round 22 17 funds", "review_picks_commodities/returns_mix_no_curve_17_funds.csv")): z = pd.read_csv(RS / "round22" / p, index_col=0, parse_dates=True).iloc[:, 0]; j = pd.concat([L, z], axis=1).dropna(); print("small 40k against", nm, "day", round(j.corr().iloc[0, 1], 2), "week", round(wk(j).corr().iloc[0, 1], 2))
W = scale(X[N], r[N]); h = contracts(W, S, 40000.).shift(2).fillna(0)["2005":]; s = np.sign(h); print("trades", int(((s != s.shift()) & (s != 0)).sum().sum()), "days with a position", {c: round(100 * float((h[c] != 0).mean())) for c in N}, "contracts mean when held", {c: round(float(h[c].abs()[h[c] != 0].mean()), 1) for c in N})
b = np.random.default_rng(1); m = (1 + L).resample("ME").prod() - 1; v = m.to_numpy(); bs = [v[(b.integers(0, len(v) - 6, len(v) // 6 + 1)[:, None] + np.arange(6)).ravel()[:len(v)]] for _ in range(4000)]; bs = [y.mean() / y.std() * 12 ** .5 for y in bs]; print("Sharpe of the 40k run, blocks of 6 months, 5 to 95%", np.percentile(bs, [5, 95]).round(2), "one-year loss chance", round(float((L.rolling(252).sum().dropna() < 0).mean()), 2))
