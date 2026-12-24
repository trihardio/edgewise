"""The new YAML through the app's own signals, then: single accounts, sizes, costs, delay, luck, do-not-hold list, tester view by year.
Also the strength floor (12-month gain over swing above 2 or 3) added to the 18 old files, and to the recovery state."""
import itertools
import json

from idx_grid import *  # noqa: F403

m = panel(); patch(m); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); days = T.days; i10 = days.searchsorted(pd.Timestamp("2010-01-01")); liq = m["liq"].to_numpy(); C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float)
f = lambda s: {k: round(float(v), 2) for k, v in stats(s).items()}; Y = lambda s: {y: round(float(v), 1) for y, v in years(s).items()}; plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None)
sp = spec_of("idx-year-high-leaders", "scripts/research/round22/rule_files/yaml"); man = manage_of(sp); n = C.shape; ent, xl, sd = np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan, "float32")
for j in T.k:
    df, k = bars(m, j); s = build_signals(sp, df); ent[k, j], xl[k, j], sd[k, j] = s["long_entry"].to_numpy(bool), np.asarray(s["exit_long"], bool), s["stop_dist"].to_numpy(float)
np.savez_compressed(DATA / "sig_new-year-high-leaders.npz", ent=ent, xl=xl, sd=sd); sig = dict(ent=ent, xl=xl, sd=sd); e = ent & liq; print("candidates a day", round(float(e[i10:].sum(1).mean()), 1), "days with none", round(float((e[i10:].sum(1) == 0).mean()), 2))
panel_e = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & ((Cf / Cf.shift(5) - 1).to_numpy(float) < .2) & (C >= .95 * hi) & (S > 3) & g["notbear"][:, None] & liq; print("same as the array version:", round(float((panel_e & e).sum() / (panel_e | e).sum()), 3))
eq = dict(slots=10, wmax=.1, risk=9.); own = dict(risk=.02, wmax=.1); app = dict(risk=.01, wmax=.2)
def many(q, kw, seeds=10, **k):  # noqa: E302
    t = trades(T, q, man, every=True, **k); r = [account(T, t, seed=i, **kw) for i in range(seeds)]; c = [f(s["2013":])["cagr"] for s in r]; s = r[int(np.argsort(c)[len(c) // 2])]; return sorted(c), s
for nm, kw in (("ten slots of 10%", eq), ("as the file: 2% risk, at most 10%", own), ("as the paper bot: 1% risk, at most 20%", app), ("five slots of 20%", dict(slots=5, wmax=.2, risk=9.)), ("fifteen slots", dict(slots=15, wmax=1 / 15, risk=9.))):
    c, s = many(sig, kw); print(nm.ljust(40), "single accounts 2013 on", c, "| median one", f(s["2013":]), "2022 on", f(s["2022":]), Y(s), flush=True)
    if nm.startswith("as the file"): s.rename_axis("date").to_csv(HERE / "returns_year_high_leaders_yaml.csv"); med0 = s
print("without the best year", f(med0["2013":][med0["2013":].index.year != 2025]), "| 2013-17, before any of the files was written", f(med0["2013":"2017"]))
c, s = many(sig, own, cost=2.); print("double costs", c, f(s["2013":]), "2022 on", f(s["2022":])); lag = dict(sig, ent=np.vstack([np.zeros((1, n[1]), bool), ent[:-1]])); c, s = many(lag, own); print("one session late", c, f(s["2013":]), flush=True)
rg = np.random.default_rng(5)
def lucky(base): q = np.zeros_like(e); [q.__setitem__((d, rg.choice(np.flatnonzero(base[d]), min(int(e[d].sum()), int(base[d].sum())), replace=False)), True) for d in np.flatnonzero(e.any(1)) if base[d].any()]; return dict(sig, ent=q)  # noqa: E302, E704
up = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & liq & np.isfinite(sd); near = up & (C >= .95 * hi)
for nm, b in (("near the year high, any strength", near), ("near the high, strength under 3", near & ~(S > 3)), ("uptrend", up), ("any tradable stock", liq & np.isfinite(sd))): print("random stocks, same number a day:", nm, sorted(f(account(T, trades(T, lucky(b), man, every=True), seed=i, **own)["2013":])["cagr"] for i in range(20)), flush=True)
sys.path.insert(0, str(RES / "round21/review_vetoes")); from i_util import mask  # noqa: E402
A_, G_ = pd.read_parquet(RES / "round21/review_vetoes/data/my_idx_flags.parquet"), pd.read_parquet(RES / "round21/vetoes/data/idx_flags.parquet"); F = pd.concat([G_[~G_.kind.isin(["join", "leave"])], A_[A_.kind.isin(["join", "leave"])]]); ban = np.zeros_like(liq)
for y, L in json.load(open(RES / "round21/review_vetoes/data/my_idx_picks.json"))["picks"].items(): w = days.year == int(y); ban[w] = mask(F, days, T.cols, [tuple(v) for v in L])[w]
t0, t1 = trades(T, sig, man, every=True), trades(T, dict(sig, ent=ent & ~ban, xl=xl | ban), man, every=True); a = [account(T, t0, seed=i, start="2022-01-01", **own) for i in range(10)]; b = [account(T, t1, seed=i, start="2022-01-01", **own) for i in range(10)]; d = sum(b) / 10 - sum(a) / 10
print("do-not-hold list, 2022 on, mean of 10 accounts: without", f(sum(a) / 10), "with", f(sum(b) / 10), "by year", {y: round(Y(sum(b) / 10)[y] - Y(sum(a) / 10)[y], 1) for y in range(2022, 2027)}, "t", round(float(d.mean() / d.std() * len(d) ** .5), 2), flush=True)
one = trades(T, sig, man); one = one[one.tin >= i10]; one["y"] = days[one.tin].year; q = one.groupby("y"); print("tester view", dict(n=len(one), win=round(100 * float((one.ret > 0).mean()), 1), R=round(float(one.R.mean()), 2), avg=round(100 * float(one.ret.mean()), 2), days=int(one.sig.nunique()), stocks=int(one.j.nunique()), no5=round(float(one.sort_values("R").R[:-5].mean()), 2)), "R by year", q.R.mean().round(2).to_dict(), "n", q.size().to_dict(), flush=True)

print("\nstrength floor on the old files: as written, S > 2, S > 3; ten slots of 10%, 2013 on: a year / Sharpe / fall, then 2022 on (mean of 5 random orders)")
for st in DAILY:
    zz = np.load(DATA / f"sig_{st}.npz"); q = {k: zz[k] for k in zz.files}; mn = manage_of(spec_of(st)); o = []
    for k_ in (None, 2., 3.):
        t = trades(T, q, mn, (S > k_) if k_ else None, every=True); s = sum(account(T, t, seed=i, **eq) for i in range(5)) / 5; v = f(s["2013":]); o.append(f"{v['cagr']:6.1f} {v['sh']:5.2f} {v['dd']:5.1f} | {f(s['2022':])['cagr']:6.1f} | n {len(trades(T, q, mn, (S > k_) if k_ else None))}")
    print("  ", st[4:].ljust(36), "  ||  ".join(o), flush=True)
reg = m["reg"]; print("recovery as a state, random order (mean of 5)")
for L_, k_ in itertools.product((40, 60, 120), (None, 1., 2., 3.)):
    r_ = ((reg >= 0) & (reg.rolling(L_, min_periods=1).min() < 0)).to_numpy()[:, None]; q = dict(ent=(C > z["ma50"]) & (C >= .95 * hi) & r_ & ((S > k_) if k_ else True), xl=X[EXITS[2]][0], sd=5 * a14); t = trades(T, q, plain, every=True); s = sum(account(T, t, seed=i, **eq) for i in range(5)) / 5; print("  ", L_, k_, f(s["2013":]), "2022 on", f(s["2022":])["cagr"], Y(s), flush=True)
