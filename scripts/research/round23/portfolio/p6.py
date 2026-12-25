"""Step 6: the results that came in late, on top of the new accounts: three coin books of all_versions, Drug News Short (on spare margin, planned against zero; or with money of its own), Lean with both crowds. Round 22's crash reading, because the corrected one knows only Flow and Lean."""
from base23 import *
rd = lambda p: M.day(pd.read_csv(R23 / p)); flat = lambda s, c: s - max(0, np.log1p(s).mean() * 365 - np.log1p(c / 100)) / 365; dr = rd("review_fda_small/returns_drug_news_short_corrected.csv"); bill = BILL.reindex(dr.index, method="ffill").fillna(0)
fm, ca, mi = rd("review_all_versions/returns_flow_machine_two_layers_corrected.csv"), rd("all_versions/returns_small_coin_carry_five.csv"), rd("review_all_versions/returns_miner_all_three_bands_corrected.csv"); print("Drug News Short", summ(dr)); d2 = flat(dr, 100 * ((1 + dr).prod() ** (365 / len(dr)) - 1) - 5.2)
W = world(0, [("x_machine", "cr", fm, flat(fm, 20.), .6, None, "USD"), ("x_carry", "cr", ca, flat(ca, 13.8), .6, None, "USD"), ("x_miner", "cr", mi, flat(mi, 7.3), .6, None, "USD"), ("drugown", "us", dr + bill, d2 + bill, .5, None, "USD")]); M.CRASH["x_carry"] = .1
NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]; print((W[2].loc[["x_machine", "x_carry", "x_miner", "drugown"], ["years", "mean", "vol", "plan", "x2"]].astype(float) * [1, 100, 100, 100, 100]).round(1).to_string())
def margin(V, n, s1, s2, size, h=.5):
    R, R2, T, D = (z.copy() for z in V); M.PL[n] = "us"; M.G[n] = 0.; M.WHEN[n] = "now"; M.ALL[n] = (None, "us", 0, h, None, 0, None, "USD", "now"); M.NAMES.append(n) if n not in M.NAMES else 0; i = (R.index >= s1.index[0]) & (R.index <= END)
    for Z, s in ((R, s1), (R2, s2)): z = s.reindex(R.index); z[i] = z[i].fillna(0); Z[n] = z
    t = M.plan(R, [n]).loc[n].copy(); r = R.loc[:END, n].dropna(); mu = min(r.mean(), r["2022":].mean()) * 365; t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * h, r.mean() * 365 - 1.75 * t.vol / t.years ** .5; t["plan"] = min(t.a, t.b); t["x2"] = (np.log1p(R.loc[:END, n]).mean() - np.log1p(R2.loc[:END, n]).mean()) * 365; T.loc[n] = t.reindex(T.columns); D[n] = M.dense(R, [n])[n]; OVER[n] = size; return R, R2, T, D
for a in ("steady", "aggressive"):
    cap, fc, fu = ACC[a]; V = put_day(*W, NEW, cap, fc, fu); base = row(V, "new", NEW + ["dayh"], cap, fc, fu); print(a, "new account, round 22 reading", float(base["plan"]), float(base["bad"]))
    def go(n, menu, V=V): r = row(V, n, menu, cap, fc, fu); g = gain(r["x"], base["x"]); print(a, n, {k: float(r[k]) for k in ("plan", "bad", "half", "plan2", "bad2", "t_yr", "t_dd", "t_x2")}, "added", tuple(float(z) for z in add(r, base)), "2x", float(add(r, base, True)), g, flush=True)
    for n in ("x_machine", "x_carry", "x_miner", "drugown"): go(n + " as one more book", NEW + ["dayh", n])
    go("Lean with both crowds", ["f_bnet", "l_bnet"] + NEW[2:] + ["dayh"])
    for s in (.5, 1.): Z = margin(V, "drug", dr, d2, s); go(f"Drug News Short on margin, {s}x the US money (plan {100*Z[2].loc['drug','plan']:.1f}%)", NEW + ["dayh", "drug"], Z); OVER.pop("drug")
    OVER.clear()
