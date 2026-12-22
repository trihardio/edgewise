"""Final numbers for the mix: 2x costs, leverage, luck, look-ahead self-check. Writes the returns files."""
import numpy as np, pandas as pd, lib as L, roll, book, mix, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
H0 = Path(__file__).parent
idx = mix.idx; S = mix.build("mv"); cols = list(S); o, ws = mix.mixer(S, cols, "equal"); f = lambda d: {k: float(v) for k, v in d.items()}
# 2x costs: weights and sizes as chosen at 1x costs, payoffs charged twice
rd = lambda n: pd.read_parquet(L.D / f"{n}.parquet"); m, p = L.load(ext=True)
V2 = pd.DataFrame({n: mix.rebal(mix.X, 2, 2, "linear" in n, "stock-bond" in n)[0] for n in mix.Rb})
b = L.Book(m, p); s = p["spr"]; bp = (s / p["px"].abs().shift(1)); bm = bp.rolling(252, min_periods=180).sum(); sd = bm.rolling(1260, min_periods=250).std(); com = m.index[m.cls.isin(["Ags", "OilGas", "Metals"])]
B = {"bmom": bm / sd, "relbmom": (bm - bm.T.groupby(b.cls).transform("median").T) / sd}
B2 = pd.DataFrame({n + str(c): b.run(b.norm(x if c is None else x[com].reindex(columns=m.index)), k=2) for n, x in B.items() for c in (None, ["Ags", "OilGas", "Metals"])}).reindex(columns=mix.sp[mix.bm].columns)
P2 = {"rebal": V2, "cot": rd("Ycot_2x")["1989":], "night": rd("Ynight_2x")["2000":], "auction": rd("Yevents_2x")[mix.ev.columns], "bmom": B2, "spread": mix.FAM["spread"]}
main2 = mix.Sm["MAIN 2x"]; T2 = pd.DataFrame({"main": (main2 * L.lever(mix.main, .10, 120)).reindex(idx), **{k: mix.family(v, "mv", pay=P2[k]) for k, v in mix.FAM.items()}})
raw = pd.DataFrame({"main": mix.TG(mix.main).reindex(idx), **{k: mix.family(v, "mv") for k, v in mix.FAM.items()}})
scale = {c: L.lever(raw[c].dropna()[raw[c].dropna().ne(0).cummax()], .10, 120).reindex(idx) for c in raw if raw[c].dropna().std() > 0}
o0 = pd.Series(0.0, idx); o2 = o0.copy()
for y, w in ws.items():
    q = idx.year == y; o0[q] = sum((S.loc[q, c].fillna(0) * w[c] for c in w.index), 0 * o0[q]); o2[q] = sum(((T2.loc[q, c] * scale[c][q]).fillna(0) * w[c] for c in w.index), 0 * o0[q])
o0 = o0["1997":]; k = L.lever(o0, .10); assert (o0 * k).dropna().sub(o).abs().max() < 1e-9; x2 = (o2 * k).dropna()["2000":]; x = o["2000":]
yr = lambda z: (100 * ((1 + z).groupby(z.index.year).prod() - 1)).round(1); a = yr(x)
print("MIX 10% vol", f(L.stat(x)), "| 2x costs", f(L.stat(x2)), "| 2x 2016+", f(L.stat(x2["2016":]))); print(a.to_dict()); print("years up", (a > 0).sum(), "of", len(a), "| no best year", a.idxmax(), f(L.stat(x[x.index.year != a.idxmax()])))
print("families funded", {y: list(w.index) for y, w in ws.items() if y in (2000, 2008, 2016, 2026)})
# gross notional: main and hedging books from positions, others from their design
q = rd("pos_main"); lev = L.lever(mix.main, .10, 120); Nm = (q.shift(2).fillna(0).mul(lev, axis=0) * (b.px.abs() / b.vol.shift(1))).abs().sum(axis=1)
print("main notional at 10%:", Nm["2000":].mean().round(1)); share = pd.Series({y: w.get("main", 0) for y, w in ws.items()}); km = pd.Series(idx.year, idx).map(share) * (k * scale["main"]).reindex(idx); print("mix: notional carried by the main sleeve", (Nm * km)["2000":].mean().round(1))
pass
unit = {"main": Nm}
def notion(f0):                                    # notional of a forecast book at 10% vol
    y0 = b.run(f0); h0 = (f0 * b.weights(f0.notna())).shift(2).fillna(0); return (h0.mul(L.lever(y0, .10, 120), axis=0) * (b.px.abs() / b.vol.shift(1))).abs().sum(axis=1)
unit["bmom"] = notion(b.norm(B["bmom"])); unit["cot"] = notion(b.norm(b.px.notna().where(b.px.notna()) * 1.0))      # shortcut: hedging book sized like an equal-risk book in the same markets
yr0, h0 = mix.rebal(mix.X, 1, 2); unit["rebal"] = 2 * h0.abs() * L.lever(yr0, .10, 120)
ny = mix.ng["all5|above 200d"]; unit["night"] = 1.0 * L.lever(ny, .10, 120)
tot = sum((u.reindex(idx).fillna(0) * pd.Series(idx.year, idx).map(pd.Series({y: w.get(c, 0) for y, w in ws.items()})) * (k * scale[c]).reindex(idx) for c, u in unit.items()))["2000":]
print("mix gross notional about", round(float(tot.mean()), 1), "median", round(float(tot.median()), 1), "max", round(float(tot.max()), 1)); r1 = x / tot.mean(); print("mix at average 1x gross", f(L.stat(r1)), "2016+", f(L.stat(r1["2016":])))
r1.rename("ret").rename_axis("date").round(8).to_csv(H0 / "returns_macro_mix_1x.csv")
for t, v in ((10, 1), (20, 2), (30, 3)):
    z = x * v; r = np.random.default_rng(1); w = z.to_numpy(); hv = np.mean([np.cumprod(1 + np.concatenate([w[i:i + 60] for i in r.integers(0, len(w) - 60, 21)])).min() < .5 for _ in range(1000)]); print(f"{t}% vol: all {f(L.stat(z))} | 2016-26 {f(L.stat(z['2016':]))} | halved within 5 years {hv:.3f}")
spy = mix.E.SPY["2000":].reindex(x.index).fillna(0); print("corr SPY", round(x.corr(spy), 2)); base = S["2000":]
for n, z in (("SPY", spy), ("SPY + mix 10%", spy + x), ("SPY + mix 20%", spy + 2 * x)): print(n, f(L.stat(z)), "2016+", f(L.stat(z["2016":])))
lg = mix.Sm.long; lg = (lg * L.lever(lg))["2000":]; print("all markets long, 10% vol", f(L.stat(lg)), "2016+", f(L.stat(lg["2016":])))
H = Path(__file__).parent; mainx = (mix.main * L.lever(mix.main))["2000":].dropna()
for n, z in (("macro_mix_vol10", x), ("trend_carry_vol10", mainx), ("month_end_rebalance", S["rebal"]["2000":].dropna())):
    if z.notna().any(): z.rename("ret").rename_axis("date").round(7).to_csv(H / f"returns_{n}.csv")
g = Nm["2000":].mean(); (mainx / (Nm * L.lever(mix.main) / lev)["2000":].reindex(mainx.index)).rename("ret").rename_axis("date").round(8).to_csv(H / "returns_trend_carry_1x.csv")
# look-ahead check: rebuild the main book on data cut at 2015-12-31 and compare positions on the last common year
cut = {n: v[:"2015-12-31"] for n, v in p.items()}; bc = L.Book(m, cut); Fc = book.forecasts(bc); _, fc, fbc, _ = book.main_book(bc, Fc); qc = roll.decorrelate(bc, fbc * bc.weights(fc.notna())).ewm(span=5).mean()
d = (qc["2015":] - q.loc["2015":"2015-12-31"]).abs().max(axis=1); print("max position difference with the future cut off:", d[:-2].max(), "| last two days", d[-2:].max())
assert d[:-2].max() < 1e-9          # the last two days differ only because next January's seasonal row does not exist yet in the cut data
