"""2023-26 on exchange files, lab's January picks and its start in cash on 2022-12-01, my simulator. Plus counts and the source of open prices."""
import json; from book import *
xi = {"t60tr3": 0, "t126ma100": 1, "t250ma200": 2, "t250ma100": 3}; rk = {"resmom": "mom", "lowvol": "calm", "reslow": "sum"}
tr = lambda v: (lambda a: (rk[a[2]], int(a[1]), int(float(a[4]) > 0), int(a[3] == "bull"), xi[a[0]]))(v.split("|"))
D = load("splice"); days = pd.DatetimeIndex(D["days"]); S = np.load(ME / "data/sig.npz")["S"].any(0); t1 = days.searchsorted(pd.Timestamp("2022-12-01"))
for nm, f in (("trend", "state_picks"), ("rescue", "fin_picks")):
    P = {int(y): [tr(v) for v in p] for y, p in json.load(open(ME.parent / f"rescue_stocks/data/{f}.json")).items()}
    F = features(D) if nm == "trend" else features(D, state=False, breadth=0)
    if nm == "rescue":
        for k in ("mom", "calm"): F[k][~S] = np.nan
        pr = lambda v: pd.DataFrame(v).rank(axis=1, pct=True).to_numpy(np.float32); F["sum"] = pr(F["mom"]) + pr(F["calm"]); F["cand"] &= S
    base = {k: F[k] for k in ("mom", "calm", "sum")}; out = []
    for s in range(13):
        if s:
            u = np.random.default_rng(s).random(S.shape, np.float32) > .2
            for k in base: F[k] = np.where(u, base[k], np.nan).astype(np.float32)
        R = {v: pd.Series(run(D, F, v, t1, eq0=2e7)[0], days).pct_change().fillna(0) for v in {v for y in range(2023, 2027) for v in P[y]}}
        z = pd.concat([(lambda w: w / w.shift(1).fillna(1) - 1)((1 + pd.DataFrame({v: R[v][days.year == y] for v in P[y]})).cumprod().mean(axis=1)) for y in range(2023, 2027)])
        if not s: stats(z, nm + " lab picks, exchange files")
        else: out.append(((1 + z).prod() ** (252 / len(z)) - 1) * 100)
    print("   a fifth missed 5/50/95%", np.percentile(out, [5, 50, 95]).round(1))
    print("   candidates a year", pd.Series(F["cand"].sum(1), days).groupby(days.year).sum()[lambda q: q.index >= 2022].to_dict())
