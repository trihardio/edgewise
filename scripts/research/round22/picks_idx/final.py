"""The new ranking, judged as picks. Six scores (neural, Vote Book weight, four learned ones), each refitted every January on finished results only. A stock's rank = how many of the six put it in the day's best 5%,
   ties by their mean. Parts: order | rolling | luck | grades | calib | live."""
from grid2 import *
import chain; Y0 = chain.Y0 = 2013
LEAN = len(sys.argv) < 3 or sys.argv[2] != "full"          # "full": the first learned scores, which also read reports, flags, the scan and the two live books
if LEAN:
    m = pd.read_parquet(D / "ml2_lean.parquet")
    for q in ("ret", "top", "rank", "up"): SC[q] = pr(np.where(M["liq"], dense(m, q), np.nan))
SIX = ["n", "v", "ret", "top", "rank", "up"]; L = M["liq"]; pd.set_option("display.width", 240); pd.set_option("display.max_columns", 40)
def six(cut=.95, ks=SIX):
    s = [M["v"] if q == "v" else SC[q] for q in ks]; c = sum((nz(x) >= cut).astype("int8") for x in s); m = sum(nz(x) for x in s) / len(s); return np.where(L, c, -1), np.where(L & np.isfinite(SC["ret"]), c + m, np.nan)
CNT, NEW = six()
def pick_stats(o, f, k): q = np.take_along_axis(f, np.maximum(o, 0), 1)[k]; q = q[(o[k] >= 0) & np.isfinite(q)]; return dict(picks=len(q), up=100 * (q > 0).mean(), win=100 * q[q > 0].mean(), loss=100 * q[q <= 0].mean())
def row(n, o, h, ref=None, tag=""):
    f = M[f"f{h}{tag}"]; r = res(o, f); k = YR >= Y0; d = report(n, r, r if ref is None else ref, h); d["up_days"] = d.pop("up"); mon = pd.Series(r[k]).groupby(MO[k]).mean(); d.update(pick_stats(o, f, k)); d["green_months"] = 100 * (mon > 0).mean(); d["years_up"] = sum(float(q) > 0 for q in d["years"].split()); return d
APP = top(-M["pos"], M["listed"] & L); THIN = top(-M["pos"], M["listed"]); COLS = ["name", "h", "days", "picks", "up", "mean", "med", "win", "loss", "vs_old", "t_old", "t", "exbest", "green_months", "years_up"]
def order():
    rows = []
    for h in HS:
        a = res(APP, M[f"f{h}"]); a2 = res(APP, M[f"f{h}_2x"]); O = {"new": top(NEW, L), "new, cut 2.5%": top(six(.975)[1], L), "new, cut 10%": top(six(.9)[1], L), "new, only in the app's list": top(NEW, L & M["listed"]), "new, over Rp 5 bn a day": top(NEW, L & (nz(M["v20"]) >= 5e9)), "new, without bad reports and banned": top(NEW, L & ~M["bad"]),
             "new, without the learned four": top(six(ks=["n", "v"])[1], L), "new, learned four only": top(six(ks=SIX[2:])[1], L), "one-year calm strength only": top(M["c"], L), "app": APP}
        for n, o in O.items(): rows.append(row(n, o, h, a))
        rows.append(row("new, 2x costs", O["new"], h, a2, "_2x")); rows.append(row("app, 2x costs", APP, h, a2, "_2x"))
        o1 = np.vstack([np.full((1, 3), -1), O["new"][:-1]]); rows.append(row("new, bought one day late", o1, h, a))
        for g, m in (("breadth over 40%", M["breadth"] >= .4), ("breadth under 40%", M["breadth"] < .4), ("breadth over 50%", M["breadth"] >= .5)): x = np.where(m[:, None], O["new"], -1); rows.append(row(f"new, {g}", x, h, a)); x = np.where(m[:, None], APP, -1); rows.append(row(f"app, {g}", x, h, a))
    r = pd.DataFrame(rows); r.to_csv(D / "final_order.csv", index=False)
    for h in HS: print(r[r.h == h][COLS].round(1).to_string(index=False))
    print(r[(r.h == 20) & r.name.isin(["new", "app", "new, bought one day late"])][["name", "years"]].to_string(index=False)); o = top(NEW, L); k = YR >= Y0; j = o[k]; f = np.take_along_axis(M["f20"], np.maximum(o, 0), 1)[k]; s = pd.DataFrame(dict(j=j.ravel(), mo=np.repeat(MO[k], 3), f=f.ravel())).dropna(); s = s[s.j >= 0]
    e = s.groupby(["j", "mo"]).f.mean(); by = s.groupby("j").f.sum().sort_values(ascending=False); nm = np.load(D / "names.npy"); print("different stocks", s.j.nunique(), "stock-months", len(e), "mean of stock-months", round(100 * e.mean(), 2), "t", round(e.groupby(level=1).mean().pipe(lambda x: x.mean() / x.std() * len(x) ** .5), 2), "| best ten stocks", list(nm[by.index[:10]]), "share of the sum", round(by.iloc[:10].sum() / s.f.sum(), 2), "mean without them", round(100 * s[~s.j.isin(by.index[:10])].f.mean(), 2))
def rolling():
    """The order alone is chosen each January (no gate), from all 26 scores x pools x vetoes x size floors."""
    out = np.load(D / "grid2.npy"); k = np.array([v[4] == "none" for v in V2]); id_ = np.flatnonzero(k); rows = []; a = {h: res(APP, M[f"f{h}"]) for h in HS}
    from chain2 import picks
    for K in (1, 10, 40):
        P = {Y: id_[p] for Y, p in pick_versions(out[id_], K).items()}; o = picks(P); np.save(D / f"rolling_{K}.npy", o); print(K, {Y: V2[p[0]][:4] for Y, p in P.items()} if K == 1 else ""); rows += [row(f"chosen each January, {K}", o, h, a[h]) for h in HS]
    r = pd.DataFrame(rows); print(r[COLS].round(1).to_string(index=False)); print(r[r.h == 20][["name", "years"]].to_string(index=False)); r.to_csv(D / "final_rolling.csv", index=False)
def luck(n=200):
    """The same three-a-day with a rank that belongs to another stock: each month every liquid stock gets the new rank of a random one (so ranks last as long as real ones); and random names of the strongest fifth."""
    g = np.random.default_rng(1); k = YR >= Y0; f = M["f20"]; real = np.nanmean(res(top(NEW, L), f)[k]); um = np.unique(MO); X = np.nan_to_num(NEW, nan=-9).astype("float32"); a, b = [], []
    for z in range(n):
        S = np.empty_like(X)
        for m in um: d = MO == m; S[d] = X[d][:, g.permutation(N)]
        a.append(np.nanmean(res(top(np.where(L, S, np.nan), L), f)[k])); R = np.empty_like(X)
        for m in um: d = MO == m; R[d] = g.random(N)
        b.append(np.nanmean(res(top(np.where((M["c"] >= .8) & L, R, np.nan), L), f)[k]))
    print("real", round(100 * real, 2), "| ranks dealt to other stocks: mean", round(100 * np.mean(a), 2), "best of", n, round(100 * max(a), 2), "| random names of the strongest fifth: mean", round(100 * np.mean(b), 2), "best", round(100 * max(b), 2))
if __name__ == "__main__": {"order": order, "rolling": rolling, "luck": luck}[sys.argv[1]]()
