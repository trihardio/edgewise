"""State entries: buy on any day the condition holds, not only on the trigger day. A. checks on the Leaders rule file (chain of idx2.py):
random order, costs, a day late, random stocks, do-not-hold list, slots. B. the same turn for idx-recovery-leaders. C. both together."""
import itertools
import json

from idx_grid import *  # noqa: F403

m = panel(); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); days = T.days; i10 = days.searchsorted(pd.Timestamp("2010-01-01")); dd = days[i10:]; yr = dd.year.to_numpy()
sh = lambda q: np.nan_to_num(q.mean(0) / np.where(q.std(0) > 0, q.std(0), np.inf) * 242 ** .5)
C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float); liq = m["liq"].to_numpy(); r5 = (Cf / Cf.shift(5) - 1).to_numpy(float)
trend = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & (r5 < .2); plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None); kw = dict(order=S, slots=10, wmax=.1, risk=9.)
f = lambda s: {k: float(v) for k, v in stats(s).items()}
def chain(r, names, y0=2013):  # noqa: E302
    ch, pk = [], {}
    for y in range(y0, 2027): p = int(sh(r[yr < y]).argmax()); pk[y] = p; ch.append(r[yr == y, p])
    return pd.Series(np.concatenate(ch), dd[yr >= y0], name="ret"), pk
def splice(run, pk):  # the same yearly picks with another account: run(version) -> daily returns from 2010  # noqa: E302
    memo = {p: run(p) for p in set(pk.values())}; return pd.Series(np.concatenate([memo[p][yr == y] for y, p in pk.items()]), dd[yr >= min(pk)], name="ret")
names = [n for n in itertools.product(["none", "notbear", "bull", "br40", "br50"], [1.0, 1.5, 2.0, 2.5], [.9, .95], EXITS[2:5])]
q = np.load(DATA / "grid2_leaders.npz"); lab = list(q["names"]); r = q["r"][:, [lab.index(str(n)) for n in names]].astype(float); s, pk = chain(r, names); print("A. chain as before", f(s), "trades of the 2027 pick", flush=True)
sigA = lambda n: dict(ent=trend & (C >= n[2] * hi) & (S > n[1]), xl=X[n[3]][0], sd=X[n[3]][1] * a14)
late = lambda e: np.vstack([np.zeros((1, e.shape[1]), bool), e[:-1]])
def run(n, cost=1., lag=False, ban=None, seed=None, rand=None, gate=True, **k):  # noqa: E302
    q = sigA(n); e = q["ent"] & (g[n[0]][:, None] if gate else True)
    if rand is not None:                                        # as many stocks a day from a wider list, the same exits
        w = e & liq; base = rand & liq & np.isfinite(q["sd"]); e = np.zeros_like(w); rg = np.random.default_rng(seed)
        for d in np.flatnonzero(w.any(axis=1)): c = np.flatnonzero(base[d]); e[d, rg.choice(c, min(int(w[d].sum()), len(c)), replace=False)] = True
    if lag: e = late(e)
    x = q["xl"]
    if ban is not None: e, x = e & ~ban, x | ban
    o = dict(kw, **k) | (dict(order=None, seed=seed) if seed is not None else {}); return account(T, trades(T, dict(ent=e, xl=x, sd=q["sd"]), plain, cost=cost, every=True), **o).to_numpy()
say = lambda a, s: print(f"   {a:46s}", f(s), "2022 on", f(s["2022":]), flush=True)
N = lambda **k: splice(lambda p: run(names[p], **k), pk)
base = N(); assert abs(f(base)["cagr"] - f(s)["cagr"]) < .2, "the account changed between idx2 and idx3"
s.rename_axis("date").to_csv(HERE / "returns_leaders_rule_file.csv"); print("   years", {y: float(v) for y, v in years(s).items()}, "without the best", f(s[s.index.year != 2025]))
for a, k in (("double costs", dict(cost=2.)), ("one session late", dict(lag=True)), ("1% risk a trade, 20% a stock, as the files", dict(risk=.01, wmax=.2, slots=99)), ("2% risk, 10% a stock", dict(risk=.02, wmax=.1, slots=99)), ("5 slots of 20%", dict(slots=5, wmax=.2)), ("20 slots of 5%", dict(slots=20, wmax=.05)), ("no market gate at all", dict(gate=False))): say(a, N(**k))
R1 = [f(N(seed=i))["cagr"] for i in range(10)]; print("   random order of the rule's own list, 10 draws:", sorted(R1))
for a, w in (("any stock in an uptrend", trend), ("any tradable stock", np.ones_like(trend))): print("   random stocks,", a, sorted(f(N(seed=i, rand=w))["cagr"] for i in range(10)), flush=True)
x = json.load(open(RES / "round21/review_vetoes/data/my_idx_picks.json"))["picks"]; sys.path.insert(0, str(RES / "round21/review_vetoes")); from i_util import mask  # noqa: E402
A_, G_ = pd.read_parquet(RES / "round21/review_vetoes/data/my_idx_flags.parquet"), pd.read_parquet(RES / "round21/vetoes/data/idx_flags.parquet"); F = pd.concat([G_[~G_.kind.isin(["join", "leave"])], A_[A_.kind.isin(["join", "leave"])]]); ban = np.zeros_like(liq)
for y, L in x.items(): w = days.year == int(y); ban[w] = mask(F, days, T.cols, [tuple(v) for v in L])[w]
sb = N(ban=ban); say("with the do-not-hold list (2022 on)", sb); e_ = (sb - s)["2022":]; print("      by year", {y: round(years(sb)[y] - years(s)[y], 1) for y in range(2022, 2027)}, "t", round(float(e_.mean() / e_.std() * len(e_) ** .5), 2)); sb.rename_axis("date").to_csv(HERE / "returns_leaders_rule_file_vetoed.csv")
n = names[int(sh(r).argmax())]; sg = sigA(n); one = trades(T, dict(sg, ent=sg["ent"] & g[n[0]][:, None]), plain); one = one[one.tin >= i10]; _, k = account(T, trades(T, dict(sg, ent=sg["ent"] & g[n[0]][:, None]), plain, every=True), detail=True, **kw)
for a, t in (("tester view, one at a time in every stock", one), ("taken by the account", k)): print("  ", n, a, dict(trades=len(t), days=int(t.sig.nunique()), win=round(100 * float((t.ret > 0).mean()), 1), avgR=round(float(t.R.mean()), 2), avg=round(100 * float(t.ret.mean()), 2), loss=round(100 * float(t.ret[t.ret <= 0].mean()), 1), gain=round(100 * float(t.ret[t.ret > 0].mean()), 1), held=round(float((t.tout - t.tin).mean()), 1)), flush=True)

print("B. recovery leaders as a state"); reg = m["reg"]; rec = {k: ((reg >= 0) & (reg.rolling(k, min_periods=1).min() < 0)).to_numpy() for k in (20, 40, 60, 120)}
nb = list(itertools.product(rec, [None, .5, 1.0], ["break", .95, .9], EXITS[2:4] + EXITS[5:])); prev = np.vstack([np.full((1, C.shape[1]), np.nan), hi[:-1]]); rows = []
def sigB(n): L_, k_, a_, ex = n; e = (C > z["ma50"]) & ((C > prev) if a_ == "break" else (C >= a_ * hi)) & rec[L_][:, None]; return dict(ent=e & (S > k_) if k_ else e, xl=X[ex][0], sd=X[ex][1] * a14)  # noqa: E302, E704
for n_ in nb: rows.append(row(T, trades(T, sigB(n_), plain, every=True), **kw))
rb = np.array([o[0] for o in rows]).T.astype(float); sB, pB = chain(rb, nb); print("   rolling", f(sB), "2022 on", f(sB["2022":]), {y: float(v) for y, v in years(sB).items()}, "\n   picks", {y: nb[p] for y, p in pB.items()}, "| next", nb[int(sh(rb).argmax())], "| median version", float(np.median([f(pd.Series(rb[yr >= 2013, i], dd[yr >= 2013]))["cagr"] for i in range(len(nb))])), "share invested days", round(float((sB != 0).mean()), 2), flush=True)
sB.rename_axis("date").to_csv(HERE / "returns_recovery_rule_file.csv"); print("   file as written, ten slots of 10%", f(pd.Series(rows[nb.index((40, None, "break", EXITS[5]))][0], dd)["2013":]), "correlation A and B", round(float(s.corr(sB)), 2))
print("C. both: half and half", f((s + sB) / 2), "one account, either signal", end=" ")
bestA, bestB = {y: names[p] for y, p in pk.items()}, {y: nb[p] for y, p in pB.items()}; ys = days.year.to_numpy(); ent = np.zeros_like(liq); xl = np.zeros_like(liq); sd = np.full_like(a14, np.nan)
for y in range(2013, 2027): w = ys == y; a, b = sigA(bestA[y]), sigB(bestB[y]); ent[w] = ((a["ent"] & g[bestA[y][0]][:, None]) | b["ent"])[w]; xl[w] = a["xl"][w]; sd[w] = a["sd"][w]
sC = account(T, trades(T, dict(ent=ent, xl=xl, sd=sd), plain, every=True), start="2013-01-01", **kw); print(f(sC), "2022 on", f(sC["2022":]), {y: float(v) for y, v in years(sC).items()}); sC.rename_axis("date").to_csv(HERE / "returns_leaders_plus_recovery.csv")
