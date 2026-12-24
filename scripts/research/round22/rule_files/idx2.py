"""Second look at IDX daily. 1. years of the files as written; the 18 accounts averaged: as written, own choice, shared choice.
2. The do-not-hold list (round 21, the reviewer's yearly picks, 2022 on) on every file, against 40 random lists of the same shape.
3. The 52-week Leaders book as a rule file: a state entry the rule language can say (S = 12-month gain / 12-month swing above a floor,
near the high, averages in order), ten slots of 10%, chosen by rolling years."""
import itertools
import json

from idx_grid import *  # noqa: F403

m = panel(); T = Table(m); g, X, a14, S = prepare(m); z = exit_lines(m); days = T.days; i10 = days.searchsorted(pd.Timestamp("2010-01-01"))
for k, v in json.load(open(DATA / "base_idx.json")).items(): print(k[4:].ljust(36), " ".join(f"{x:5.0f}" for x in v["years"].values()))
c = pd.read_parquet(DATA / "chain_idx.parquet"); print("\naverage of the 18 accounts, 2013 on")
for q in ("as written", "own choice", "shared choice"):
    s = c[[x for x in c if x.endswith(q) and "foreign" not in x]].mean(axis=1); print("  ", q, stats(s), "to 2017", stats(s[:"2017"]), "2018 on", stats(s["2018":]), years(s))

print("\n2. do-not-hold list")
V = RES / "round21/vetoes"; H = RES / "round21/review_vetoes"; R20 = RES / "round20"; sys.path.insert(0, str(H)); from i_util import mask  # noqa: E402
A, G = pd.read_parquet(H / "data/my_idx_flags.parquet"), pd.read_parquet(V / "data/idx_flags.parquet"); F = pd.concat([G[~G.kind.isin(["join", "leave"])], A[A.kind.isin(["join", "leave"])]])
picks = {int(y): [tuple(w) for w in v] for y, v in json.load(open(H / "data/my_idx_picks.json"))["picks"].items()}; print("picks", picks); cols = T.cols; ban = np.zeros((len(days), len(cols)), bool)
for y, L in picks.items(): ban[days.year == y] = mask(F, days, cols, L)[days.year == y]
liq = m["liq"].to_numpy(); print("flagged share of tradable stock-days since 2022", round(float((ban & liq)[days.year >= 2022].sum() / liq[days.year >= 2022].sum()), 3)); rng = np.random.default_rng(1); pool = np.flatnonzero(liq[days.year >= 2022].any(axis=0)); used = [j for j in pool if ban[:, j].any()]
def twin(): q = np.zeros_like(ban); q[:, rng.choice(pool, len(used), replace=False)] = ban[:, used]; return q  # noqa: E704
def fam(b, stems=DAILY):  # noqa: E302
    o = {}
    for st in stems:
        zz = np.load(DATA / f"sig_{st}.npz"); sig = {k: zz[k] for k in zz.files}
        if b is not None: sig = dict(sig, ent=sig["ent"] & ~b, xl=sig["xl"] | b)
        o[st] = account(T, trades(T, sig, manage_of(spec_of(st)), every=True), order=S, start="2022-01-01")
    return pd.DataFrame(o)
A0, A1 = fam(None), fam(ban); d = A1.mean(axis=1) - A0.mean(axis=1); print("average of 18 files 2022 on: without", stats(A0.mean(axis=1)), "with", stats(A1.mean(axis=1)), "t", round(float(d.mean() / d.std() * len(d) ** .5), 2), "by year", {y: round(years(A1.mean(axis=1))[y] - years(A0.mean(axis=1))[y], 1) for y in years(d)})
gain = {k[4:]: round(float(stats(A1[k])["cagr"] - stats(A0[k])["cagr"]), 1) for k in A0}; print("  gain a year by file", gain, flush=True)
key = ["idx-turtle-breakout-sweep-v2", "idx-recovery-leaders", "idx-near-high-squeeze-release-momentum", "idx-52w-high-hold-v10", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v11"]
real = stats(fam(ban, key).mean(axis=1))["cagr"] - stats(fam(None, key).mean(axis=1))["cagr"]; tw = np.array([stats(fam(twin(), key).mean(axis=1))["cagr"] for _ in range(40)]) - stats(fam(None, key).mean(axis=1))["cagr"]; print("  six files: list", round(float(real), 2), "random lists mean", round(float(tw.mean()), 2), "beaten", round(float((real > tw).mean()), 2), flush=True)

print("\n3. Leaders as a rule file")
C = m["C"].to_numpy(float); Cf = m["C"].ffill(); hi = Cf.rolling(250, min_periods=250).max().to_numpy(float); up = (z["ma50"] > z["ma200"]) & (C > z["ma50"]) & ((Cf / Cf.shift(5) - 1).to_numpy(float) < .2); plain = dict(tstop=None, soft=None, be=None, parts=[], locks=[], trail=None, stp=None); rk = pd.DataFrame(np.where(liq & np.isfinite(S), S, np.nan)).rank(axis=1, pct=True).to_numpy()
names, out = list(itertools.product(["none", "notbear", "bull", "br40", "br50"], [1.0, 1.5, 2.0, 2.5, "top 10%"], [.9, .95], EXITS[2:5])), []; kw = dict(order=S, slots=10, wmax=.1, risk=9.)
for gn, k, a, ex in names:
    e = up & (C >= a * hi) & ((rk >= .9) if k == "top 10%" else (S > k)); t = trades(T, dict(ent=e, xl=X[ex][0], sd=X[ex][1] * a14), plain, g[gn], every=True); q = row(T, t, **kw); out.append((q[0], q[1], q[2:]))
r = np.array([o[0] for o in out]).T; dd = days[i10:]; yr = dd.year.to_numpy(); sh = lambda q: q.mean(0) / np.where(q.std(0) > 0, q.std(0), np.inf) * 242 ** .5; ok = np.array([n[1] != "top 10%" for n in names])
for lab, mk in (("rule language only", ok), ("top tenth by rank (needs a list of all stocks)", ~ok)):
    ix = np.flatnonzero(mk); ch, pk = [], {}
    for y in range(2013, 2027): p = ix[int(np.nan_to_num(sh(r[yr < y][:, ix])).argmax())]; pk[y] = names[p]; ch.append(r[yr == y, p])
    s = pd.Series(np.concatenate(ch), dd[yr >= 2013], name="ret"); fin = ix[int(sh(r[:, ix]).argmax())]; print(lab, "| rolling", stats(s), "2022 on", stats(s["2022":]), years(s), "\n   picks", pk, "| next", names[fin], stats(pd.Series(r[:, fin], dd)), "trades", out[fin][1], "| median version", np.round(np.median([stats(pd.Series(r[yr >= 2013, i], dd[yr >= 2013]))["cagr"] for i in ix]), 1), flush=True)
    s.rename_axis("date").to_csv(DATA / ("chain_leaders_file.csv" if mk is ok else "chain_leaders_rank.csv"))
np.savez_compressed(DATA / "grid2_leaders.npz", r=r.astype("float32"), names=np.array([str(n) for n in names]), n=[o[1] for o in out])
L19 = pd.read_csv(RES / "round19/idx52w/returns_leaders_rolling.csv", index_col=0, parse_dates=True).iloc[:, 0]; print("round 19 Leaders rolling, same days", stats(L19["2013":"2026-12-21"]), years(L19["2013":])); print("correlation with it", round(float(s.corr(L19)), 2))
