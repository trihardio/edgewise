"""IDX picks with the four learned scores averaged over 1, 2 (as shipped), 4, 6 or 12 refits, and with last years' forests: the three best a day (20 sessions, after costs),
grade A, how many names two separate groups of refits share, and the New Three account (reviewer's repaired account code). Arguments: picks | account"""
import sys, os, pathlib
import common as Z
WHAT = sys.argv[1]; os.chdir(Z.ROOT); P0 = Z.RES / "round22/picks_idx"; sys.path.insert(0, str(P0)); sys.dont_write_bytecode = True; sys.argv = ["persist.py", "none"]
import importlib.util
from persist import *                                  # M, SC, six, top, res, L, YR, MO, form ... as the lab judged its picks
import itertools
GOAL = ("rank", "ret", "top", "up"); u = pd.read_parquet(D / "uni.parquet", columns=["i", "j", "year"]); u = u[u.year >= 2010].reset_index(drop=True); F = {Y: np.load(Z.H / f"data/refit_{Y}.npz") for Y in range(2012, 2027)}; te = np.concatenate([F[Y]["te"] for Y in F])
U2 = u.loc[te, ["i", "j"]].reset_index(drop=True); RAW = {g: np.concatenate([F[Y][g] for Y in F], 1) for g in GOAL}; pos = {g: None for g in GOAL}
print("years", min(F), max(F), "rows", len(te), "refits", RAW["ret"].shape[0], "refits agree on `ret`:", round(float(np.corrcoef(RAW["ret"][:2, ::50])[0, 1]), 3), flush=True)
def late(back):
    """forests of the last `back` Januaries as well (two seeds each)"""
    out = {}
    for g in GOAL:
        s, n = np.zeros(len(u)), np.zeros(len(u))
        for Y in F:
            s[F[Y]["te"]] += F[Y][g][:2].mean(0); n[F[Y]["te"]] += 1; q = F[Y]["la"]; k = u.year.to_numpy()[q] <= Y + back; s[q[k]] += F[Y][g + "_late"][k]; n[q[k]] += 1
        out[g] = (s / np.maximum(n, 1))[te]
    return out
def put(sc):
    m = U2.assign(**sc)
    for g in GOAL: SC[g] = pr(np.where(M["liq"], dense(m, g), np.nan))
def judge(sc):
    put(sc); c, new = six(); o = top(new, L); k = YR >= 2013; r = res(o, M["f20"]); f = np.take_along_axis(M["f20"], np.maximum(o, 0), 1)[k]; g = (o[k] >= 0) & np.isfinite(f); mon = pd.Series(r[k]).groupby(MO[k]).mean().dropna(); y = pd.Series(r[k]).groupby(YR[k]).mean() * 100
    a = (c >= 4) & L & np.isfinite(M["f20"]); a[~k] = False; r2 = res(o, M["f20_2x"])
    return dict(mean=100 * f[g].mean(), up=100 * (f[g] > 0).mean(), med=100 * np.median(f[g]), x2=100 * np.nanmean(r2[k]), t=mon.mean() / mon.std() * len(mon) ** .5, A=100 * M["f20"][a].mean(), Aup=100 * (M["f20"][a] > 0).mean(), nA=int(a.sum()), yrs=" ".join(f"{v:.0f}" for v in y)), o, (c >= 4) & L
if WHAT == "picks":
    rows = []; k = YR >= 2013
    for n in (1, 2, 4, 6, 12):
        J, O, A_ = [], [], []
        for q in range(12 // n if n > 1 else 6): d, o, a = judge({g: RAW[g][q * n:(q + 1) * n].mean(0) for g in GOAL}); J.append(d); O.append(o[k]); A_.append(a[k])
        sh = [np.mean([len(set(x) & set(y)) / 3 for x, y in zip(O[p], O[q])]) for p, q in itertools.combinations(range(len(O)), 2)]; ja = [(A_[p] & A_[q]).sum() / (A_[p] | A_[q]).sum() for p, q in itertools.combinations(range(len(O)), 2)]
        z = pd.DataFrame(J); m = z.drop(columns="yrs").mean(); print(f"{n:2} refits x {len(J)} groups: three a day {m['mean']:+.2f}% ({z['mean'].min():.2f} to {z['mean'].max():.2f}) up {m.up:.1f}% median {m.med:+.2f} 2x {m.x2:+.2f} t {m.t:.1f} | grade A {m.A:+.2f} up {m.Aup:.1f}% n {m.nA:.0f} | same three names {100 * np.mean(sh) if sh else np.nan:.0f}% same grade A {100 * np.mean(ja) if ja else np.nan:.0f}% | {J[0]['yrs']}", flush=True)
        rows.append(dict(refits=n, **m)); Z.trial("idx_picks", f"{n} refits", n, dict(cagr=round(m["mean"], 2), sharpe=round(m.t, 2), dd="", nobest="", yrs=J[0]["yrs"]), note="mean % of a pick in 20 sessions; t by month")
    for b in (1, 2): d, o, a = judge(late(b)); print(f"this January's two and the {b} before: three a day {d['mean']:+.2f}% up {d['up']:.1f}% 2x {d['x2']:+.2f} t {d['t']:.1f} | A {d['A']:+.2f} up {d['Aup']:.1f}% | {d['yrs']}", flush=True)
    d, o, a = judge({g: np.mean([pd.Series(RAW[g][s]).groupby(U2.i).rank(pct=True).to_numpy() for s in range(12)], 0) for g in GOAL}); print(f"12 refits, ranks averaged instead of raw scores: {d['mean']:+.2f}% up {d['up']:.1f}% t {d['t']:.1f} A {d['Aup']:.1f}%")
if WHAT == "account":
    import book as K
    src = (P0 / "book.py").read_text(encoding="utf-8"); s = src[src.index("def run("):src.index("def stat(")]
    e1 = (Z.RES / "round22/review_picks_idx/e1.py").read_text(encoding="utf-8"); a = e1.index("for x, y, n in ((\"px"); exec(e1[a:e1.index("ns = dict(vars(K))")]); ns = dict(vars(K)); exec(s, ns); fixed = ns["run"]
    g_ = e1[e1.index("def grid("):e1.index("z = np.load(D / \"persist.npz\")")]; exec(g_)
    out = {}
    for nm, sc in {"2 refits (as shipped)": {g: RAW[g][:2].mean(0) for g in GOAL}, "another 2": {g: RAW[g][2:4].mean(0) for g in GOAL}, "a third 2": {g: RAW[g][4:6].mean(0) for g in GOAL}, "12 refits": {g: RAW[g].mean(0) for g in GOAL}}.items():
        put(sc); r, inv, dd = grid(fixed); x = chain_(r, inv, dd); al = chain_(r, inv, dd, k=len(r)); r2, _, _ = grid(fixed, cx=2.) if nm[0] in "21" and "another" not in nm else (None, 0, 0)
        for t, y, pk in ((nm + ", best 15 a year", x, 15), (nm + ", all 128", al, 128)): out[t] = y; Z.go("new_three", t + " (pots, refilled each January)", pk, y, chain_(r2, inv, dd, r, k=pk, cost=.032) if r2 is not None else None)
        np.save(Z.H / f"data/new_three_{nm.split(' ')[0]}_{nm.split(' ')[1][:3]}.npy", r)
    pd.DataFrame(out).to_parquet(Z.H / "data/new_three.parquet")
