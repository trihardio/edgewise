"""Fade the wall: coins with far more resting bids than offers fall behind (Binance book depth, every 8th day since 2023). By year, against known facts, all versions, yearly choice."""
import itertools
from d1 import *
from m2 import z, resid
P = Pan("2023-01-01"); a = "2023-03-01"; tot_ = lambda k: np.log(B[k].where(B[k] > 0) / A[k].where(A[k] > 0)); G = {}
for nm, y in (("w1", tot_(1)), ("w2", tot_(2)), ("w5", tot_(5)), ("far", far)):
    for n in (1, 3, 5, 10): G[f"{nm}_{n}"] = -ff(y.rolling(n, min_periods=max(1, n // 2)).mean())
u = P.uni(100); lc = pd.DataFrame(np.log(P.c)); mom = {n: (lc.shift(1) - lc.shift(1 + n)).to_numpy() for n in (3, 7, 30, 90)}; vol = lc.diff().rolling(30).std().shift(1).to_numpy(); fund = pd.DataFrame(P.fp).rolling(14).mean().shift(1).to_numpy(); lv = np.log(np.where(P.med1 > 0, P.med1, np.nan)); age = np.log(np.maximum(P.age1, 1.))
print("median log(bids/offers) within 5% by year", tot_(5).stack().groupby(lambda i: i[0].year).median().round(2).to_dict() if False else pd.Series(tot_(5).median(axis=1)).resample("YE").mean().round(2).tolist())
for k in ("w2_5", "w5_1", "w5_5", "w5_10", "far_1", "far_5", "far_10"): line(P, sleeves(G[k], u, 14), f"fade {k}", a)
F = G["far_5"]; has = u & ~np.isnan(F); cs = [age, vol, lv, fund, *mom.values()]; ok = [pd.Series([np.corrcoef(p, q)[0, 1] for p, q in ((z(F, u)[t][has[t]], np.nan_to_num(z(c, u))[t][has[t]]) for t in range(100, len(P.idx), 60))]).mean() for c in cs]; print("rank corr with age, vol, volume, funding, mom 3 7 30 90", np.round(ok, 2)); line(P, sleeves(resid(F, cs, u), u, 14), "far_5 less all of these", a); line(P, sleeves(np.where(np.isnan(F), 0., 1.) + 1e-6 * np.random.default_rng(0).random(u.shape), u, 14), "trap: has a value", a); line(P, sleeves(np.vstack([np.full((7, F.shape[1]), np.nan), F[:-7]]), u, 14), "a week late", a)
R, R2 = {}, {}; m = P.idx >= a; ix = P.idx[m]; tot = 0
for k, (un, uu), how, H in itertools.product(G, (("100", u), ("50", P.uni(50)), ("100nm", P.uni(100, memes=False))), ("fifth", "third", "rank"), (7, 14, 28)): W = sleeves(G[k], uu, H, how); n1, g, _ = book(P, W); q = f"{k}|{un}|{how}|{H}"; R[q] = n1[m]; R2[q] = (2 * n1 - g)[m]; tot = tot + W
R, R2 = pd.DataFrame(R, ix), pd.DataFrame(R2, ix); s = R.apply(lambda c: st(c)["sh"]); print("versions", len(s), "positive", round((s > 0).mean(), 2), "median Sharpe", round(s.median(), 2)); log([["fade_the_wall", k, round(st(R[k])["cagr"], 1), round(v, 2), "", "", ""] for k, v in s.items()])
n1, *_ = book(P, tot / len(s)); line(P, tot / len(s), "average of all, netted", a); line(P, tot / len(s), "  2x costs", a, 2.0); pd.Series(n1[m], ix, name="ret").rename_axis("date").to_csv(D / "tmp_wall_avg.csv")
for top in (1, 10, 30):
    c, c2 = [], []
    for y in range(2024, 2027): p = R[ix.year < y].apply(lambda v: st(v)["sh"]).nlargest(top).index; c.append(R[ix.year == y][p].mean(axis=1)); c2.append(R2[ix.year == y][p].mean(axis=1))
    for r, nm in ((pd.concat(c), f"yearly choice, best {top}"), (pd.concat(c2), "  2x costs")): q = st(r); print(f"{nm:28s} {q['cagr']:.1f}% Sh {q['sh']:.2f} dd {q['dd']:.0f}", {int(k): round(100 * float((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)})
