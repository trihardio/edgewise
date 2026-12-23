"""Snapback Shield, last pass: the claimed chain (long only, sized; January picks by past Sharpe) with every charge, leverage, 15% US tax on distributions, sizing by opportunity, luck and halving checks. -> returns_snapback_shield.csv"""
from chain import *
from load import load
pick = lambda A: A[[c for c in A if c[4] == "0" and c[5] > 0]]
fam = {k: pd.read_pickle(D / f"fam_{k}.pkl") for k in ("c1_d1", "c2_d1", "c1_d2")}; ch, pk = chain(pick(fam["c1_d1"]).astype("f8")); ch = ch[:"2026-12-22"]; show("SHIELD chain", ch); print(yrs(ch)); ch.rename("ret").rename_axis("date").to_csv(H / "returns_snapback_shield.csv")
for k in ("c2_d1", "c1_d2"): show(k, chain(pick(fam[k]).astype("f8"))[0])
y = (1 + ch).groupby(ch.index.year).prod() - 1; b = y.idxmax(); show(f"without {b}", ch[ch.index.year != b]); bl = BIL["2006":]; print("bills", st(bl)["cagr"], "SPY", st(E.SPY["2006":].fillna(0)), "months up %.0f%%" % (100 * ((1 + ch).resample("ME").prod() > 1).mean()))
al = pd.concat([ch - BIL, E.SPY - BIL], axis=1).dropna()["2006":]; be = al.cov().iloc[0, 1] / al.iloc[:, 1].var(); print("beta to SPY %.2f, yearly return over it %.1f%%" % (be, 100 * 252 * (al.iloc[:, 0] - be * al.iloc[:, 1]).mean()))
rg = np.random.default_rng(1)
def half(x, yrs_=5, n=2000):
    v = x.to_numpy(); L = 252 * yrs_; bad = 0
    for _ in range(n): s = rg.integers(0, len(v) - 21, L // 21); e = np.cumsum(np.log1p(v[(s[:, None] + np.arange(21)).ravel()])); bad += (np.exp(e - np.maximum.accumulate(np.maximum(e, 0))) < .5).any()
    return 100 * bad / n
for lv in (1, 1.5, 2, 2.5): z = lv * ch - (lv - 1) * (BIL + .015 / 252).reindex(ch.index); show(f"{lv}x", z); print("   chance of a 50%% fall within five years %.1f%%" % half(z))
# which funds, how often, how much tax
d = load(); q = d["div"].fillna(0); tax = (.15 * q / d["close"].shift()).reindex(ix).reindex(columns=list(p["syms"])).fillna(0).to_numpy("f8").clip(0, .02); W = {}; xs = []
for f, kap, t, a, b in (("frm", 0., .1, 2006, 2009), ("frm", .005, .1, 2010, 2014), ("ens", .01, .2, 2015, 2026)):
    s = f3b[f] - np.nan_to_num(Bf - 1) * (gm.to_numpy()[:, None] * kap); C = p["C"].astype("f8"); x, w, cd = book(s, R, C, 10, 2, s0); y1 = sized(pd.Series(x, ix), w, [], None, None, t, 40, 1.0)[0]; x2 = book(s, R - tax, C, 10, 2, s0)[0]; y2 = sized(pd.Series(x2, ix), w, [], None, None, t, 40, 1.0)[0]
    m = (ix.year >= a) & (ix.year <= b); nw = ((w > 0) & (np.vstack([np.zeros((1, w.shape[1])), w[:-1]]) == 0)); en = nw[m].sum(1); held = (w[m] > 0).sum() / max(en.sum(), 1); xs.append((y1[m], y2[m], en, held, cd[m].mean() * 252)); print(f, a, b, "buys", int(en.sum()), "buy days", int((en > 0).sum()), "average days held %.0f" % held, "trading cost %.1f%% a year" % (100 * cd[m].mean() * 252), "average daily dollar volume of funds held $%.1fm" % (np.nanmedian(np.where(w[m] > 0, p["dv"][m], np.nan)) / 1e6))
show("rebuilt from picks", pd.concat([z[0] for z in xs])); show("15% US tax on distributions", pd.concat([z[1] for z in xs]))
# opportunity sizing: hold less when the held funds' own forecast is small
s = f3b["ens"] - np.nan_to_num(Bf - 1) * (gm.to_numpy()[:, None] * .01); x, w, cd = book(s, R, p["C"].astype("f8"), 10, 2, s0); x = pd.Series(x, ix); fp = pd.Series((w * np.nan_to_num(f3b["ens"])).sum(1), ix); z = (fp / fp.expanding(250).median()).shift(1).fillna(1)
for cap in (1., 1.5):
    for g in (0, .5, 1):
        s_ = ((z ** g) * (.2 / (np.sqrt(np.maximum((x ** 2).rolling(40).mean(), (x ** 2).ewm(halflife=8).mean())).shift(1) * 252 ** .5))).clip(upper=cap).fillna(1); s_ = (s_ * 10).round() / 10; e = s_.shift(1).fillna(1); o = e * x - s_.diff().abs().fillna(0) * .0025 + (1 - e).clip(lower=0) * BIL - (e - 1).clip(lower=0) * (BIL + .015 / 252); show(f"opportunity^{g} cap {cap}", o)
