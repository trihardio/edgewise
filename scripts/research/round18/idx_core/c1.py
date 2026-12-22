from layers import *
import pickle
m, f, P = setup(); U = m["liq"] | m["mid"]; RR = rules(m, P, U); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx); c = context(m, f, P, RR)
T = pd.concat([trades(P, R, a - 700, b).assign(rule=r) for r, R in RR.items()]); mt, coef = meta(c, P, RR, T, 2008, 2019); print("meta coef 2019", dict(zip(FE + ["alt", "calm"], coef[2019].round(3))))
o = odd(idx[a:b]); M = {"odd": o, "even": ~o}
F1, F2 = "size resmom ramp & cut shock .5", "size resmom ramp & cut shock .5 & pyr2x1"
import sys
def J(name, r, R=None, cc=None): return layer_kw(name, cc or c, P, R or RR[r], r, mt)
def med(R, kw, k=1., seeds=range(9), aa=None, bb=None): return score(P, R, aa or a, bb or b, kw, seeds, k, M if aa is None else None)
print("== 2x costs"); 
for r in RR:
    for n in ("base", F1, F2): q = med(RR[r], J(n, r), 2.).median(); print(r, n[-12:], q[["cagr", "sh", "dd", "mr", "sh_odd", "sh_even"]].round(2).to_dict())
print("== 5bn tier"); R5 = rules(m, P, m["liq"]); RL = RR; 
for r in R5:
    for n in ("base", F1, F2): q = med(R5[r], J(n, r, R5[r])).median(); print(r, n[-12:], q[["cagr", "sh", "dd", "mr", "sh_odd", "sh_even"]].round(2).to_dict())
print("== eras (sharpe/dd)"); z = [idx.searchsorted(pd.Timestamp(x)) for x in ("2005-01-01", "2010-01-01", "2015-01-01")] + [b]
for r in RR:
    for n in ("base", F1, F2): print(r, n[-12:], [tuple(med(RR[r], J(n, r), aa=z[i], bb=z[i + 1]).median()[["cagr", "sh", "dd"]].round(2)) for i in range(3)])
print("== shuffled sizer (100) with the shock cut; placebo shock dates (100) with the sizer"); rng = np.random.default_rng(18)
for r in RR:
    R = RR[r]; kw = J(F1, r); real = np.median([summ(*acct(P, R, a, b, seed=s, **kw))["sh"] for s in range(9)]); tp = kw["rs"]; w = R["s"] & np.isfinite(tp); val = tp[w]; z1, z2 = [], []; ev = np.asarray(kw["cut"])
    for q in range(100):
        x = tp.copy(); x[w] = rng.permutation(val); z1.append(summ(*acct(P, R, a, b, seed=q, **{**kw, "rs": x}))["sh"])
        e2 = ev.copy(); e2[a:b] = np.roll(ev[a:b], rng.integers(250, b - a - 250)); z2.append(summ(*acct(P, R, a, b, seed=q, **{**kw, "cut": e2}))["sh"])
    print(r, "real", round(real, 2), "shuffled p50/p95", np.percentile(z1, [50, 95]).round(2), "beats", np.mean(real > np.array(z1)), "| placebo dates p50/p95", np.percentile(z2, [50, 95]).round(2), "beats", np.mean(real > np.array(z2)))
print("== paired t of daily return difference, scaled to equal volatility")
for r in RR:
    for n in (F1, F2):
        x = pd.concat([acct(P, RR[r], a, b, seed=s)[0].pct_change().fillna(0) for s in range(9)], axis=1).mean(axis=1); y = pd.concat([acct(P, RR[r], a, b, seed=s, **J(n, r))[0].pct_change().fillna(0) for s in range(9)], axis=1).mean(axis=1)
        d = y / y.std() - x / x.std(); d = d.groupby(d.index.to_period("M")).sum(); print(r, n[-12:], "t", round(d.mean() / d.std() * len(d) ** .5, 2))
sh = c["shock"][a:b]; st = sh.astype(bool) & ~sh.shift(1, fill_value=0).astype(bool); print("shock starts by year", st.groupby(st.index.year).sum().to_dict())
