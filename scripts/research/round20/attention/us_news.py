"""US winners picked by NEWS volume instead of page views: GDELT articles that name the company (gkg.py), same formulas, same 48 versions as joint.py us. A second, separate measure of attention.
us_news.py run | luck SEED N | coverage"""
import sys
mode = sys.argv[1]; SEED, ND = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 0)
import us_book as U
from us_lib import *
from lib2 import st, show, log
cal = pd.date_range("2015-06-01", days[-1] + pd.Timedelta(days=1)); jj = cols.j.to_numpy()[U.K]; at = {f"us:{int(j)}": k for k, j in enumerate(jj)}; n = len(jj)
def load():
    V = {k: np.zeros((len(cal), n), "f4") for k in ("n", "src", "tone")}
    for f in sorted((ME / "data/gkg").glob("*.parquet")):
        a = pd.read_parquet(f); a = a[a.id.isin(at)]; d = (pd.to_datetime(a.d).dt.tz_localize(None) - cal[0]).dt.days.to_numpy(); ok = (d >= 0) & (d < len(cal)); k = a.id.map(at).to_numpy()
        for c in V: V[c][d[ok], k[ok]] = a[c].fillna(0).to_numpy()[ok]
    return V


V = load(); ci = np.searchsorted(cal, days); inn = days >= cal[0]
def grid_day(x): y = np.full((T, n), np.nan, "f4"); y[inn] = x[ci[inn]]; return y
lag = lambda x, k: np.vstack([np.full((k, x.shape[1]), np.nan, "f4"), x[:-k]])
def feats(H, a, b, c):
    s28 = roll(H, 28); live = s28 >= 8; o = {"a3": np.log((roll(H, 3) + a) / (sum(lag(roll(H, 3), 7 * i) for i in range(1, 9)) / 8 + a)), "a28": np.log((s28 + b) / (lag(roll(H, 84), 28) / 3 + b)), "yoy28": np.log((s28 + c) / (lag(s28, 364) + c))}
    return {k: grid_day(np.where(live, x, np.nan)) for k, x in o.items()}
RAW = feats(V["n"], 2, 5, 5); s91 = roll(V["tone"] * V["n"], 91) / np.maximum(roll(V["n"], 91), 1); s7 = roll(V["tone"] * V["n"], 7) / np.maximum(roll(V["n"], 7), 1); TONE = {"tone7": grid_day(np.where(roll(V["n"], 7) >= 3, s7, np.nan)), "dtone": grid_day(np.where(roll(V["n"], 7) >= 3, s7 - s91, np.nan))}
def books(F, names=("a3", "yoy28", "mix"), sg=1):
    X = {}
    for m, x in U.M.items():
        for q in (.05, .1):
            win = x > 1 - q
            for f in names:
                z = U.rank(np.where(win, sg * F[f], np.nan)) > 1 - .33
                for H in (5, 21): X[f"{m} {q} {f} H{H}"] = U.ret(U.weights(z, H))[0]
    return pd.DataFrame(X)
def ranks(R, p=None):
    F = {k: U.rk(x if p is None else x[:, p]) for k, x in R.items()}; F["mix"] = (F["a3"] + F["a28"] + F["yoy28"]) / 3; return F
ser = lambda p: p.mean() / p.std()
def chain(M, first=2019): return pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:5]].mean(axis=1) for y in range(first, 2027)])
if __name__ == "__main__":
    if mode == "coverage":
        g = pd.Series(cal.year); print("articles a day", pd.Series(V["n"].sum(1)).groupby(g).median().round().to_dict()); print("days with none", pd.Series(V["n"].sum(1) == 0).groupby(g).sum().to_dict()); print("names with 8+ in 28 days", pd.Series((roll(V["n"], 28) >= 8).sum(1)).groupby(g).median().to_dict())
        x = V["n"].sum(1); m = pd.Series(x).rolling(29, center=True).median().to_numpy(); print("days under a third of the month's middle", [str(cal[i].date()) for i in np.flatnonzero(x < m / 3)][:40]); i = np.argsort(-V["n"].sum(0))[:12]; print("most named", cols.title.to_numpy()[U.K][i].tolist())
    elif mode == "run":
        F = ranks(RAW); W = {k: U.rk(np.load(O / f"F_{k}.npy", mmap_mode="r")[:, U.K]) for k in ("a3", "a28", "yoy28")}; W["mix"] = (W["a3"] + W["a28"] + W["yoy28"]) / 3; both = {k: (F[k] + W[k]) / 2 for k in W}; TN = {k: U.rk(x) for k, x in TONE.items()}
        c = [np.corrcoef(F["a28"][i][k], W["a28"][i][k])[0, 1] for i in range(700, T, 60) for k in [np.isfinite(F["a28"][i]) & np.isfinite(W["a28"][i])] if k.sum() > 50]; print("rank correlation of news and reader growth", round(float(np.mean(c)), 2))
        hasnews = np.isfinite(RAW["a28"]); B = {}
        for m, x in U.M.items():
            for q in (.05, .1):
                for H in (5, 21): B[f"{m} {q} H{H}"] = U.ret(U.weights((x > 1 - q) & hasnews, H))[0]
        B = pd.DataFrame(B); show("winners with news, all, averaged", B["2019":].mean(axis=1), 252); show("  rolling 5", chain(B), 252); out = {}
        for nm, D in (("news volume", books(F)), ("page views", books(W)), ("both", books(both)), ("news falling", books(F, sg=-1)), ("tone up", books(TN, ("tone7", "dtone"))), ("tone down", books(TN, ("tone7", "dtone"), -1))):
            [log("us_news_" + nm.replace(" ", "_"), k, D[k], 252) for k in D]; show(f"{nm}: averaged", D["2019":].mean(axis=1), 252); out[nm] = chain(D); show("  rolling 5", out[nm], 252); e = D.mean(axis=1) - B.mean(axis=1); show("  averaged minus all winners", e["2016-10":], 252)
        pd.DataFrame(out).astype("f4").to_parquet(ME / "out/us_news.parquet")
    elif mode == "hn":                                                                    # Hacker News: people who name the company, too thin for 3-day counts
        nm = pd.read_csv(ME / "data/hn_names.csv").set_index("nm").id; H = np.zeros((len(cal), n), "f4")
        for f in sorted((ME / "data/hn").glob("*.parquet")):
            a = pd.read_parquet(f); a["id"] = a.nm.map(nm); a = a[a.id.isin(at)]; d = (pd.to_datetime(a.d).dt.tz_localize(None) - cal[0]).dt.days.to_numpy(); ok = (d >= 0) & (d < len(cal)); H[d[ok], a.id.map(at).to_numpy()[ok].astype(int)] = a.who.to_numpy()[ok]
        s28, s91 = roll(H, 28), roll(H, 91); live = s91 >= 6; g = {"a28": np.log((s28 + 2) / (lag(roll(H, 84), 28) / 3 + 2)), "yoy28": np.log((s91 + 3) / (lag(s91, 364) + 3))}; g = {k: grid_day(np.where(live, x, np.nan)) for k, x in g.items()}; g["a3"] = g["a28"]; F = ranks(g)
        print("names a day", {y: int(np.isfinite(g["a28"][days.year == y]).sum(1).mean()) for y in range(2016, 2027)}); has = np.isfinite(g["a28"])
        # few winners have mentions, so: top half by mentions among the top fifth of momentum, against all of those with mentions
        X, B = {}, {}
        for m, x in U.M.items():
            win = (U.rank(np.where(has, x, np.nan)) > .8)
            for H_ in (5, 21):
                B[f"{m} H{H_}"] = U.ret(U.weights(win, H_))[0]
                for f in ("a28", "yoy28", "mix"):
                    r_ = U.rank(np.where(win, F[f], np.nan)); X[f"{m} {f} H{H_} up"] = U.ret(U.weights(r_ > .5, H_))[0]
        X, B = pd.DataFrame(X), pd.DataFrame(B); [log("us_hn", k, X[k], 252) for k in X]; show("HN names, top fifth momentum", B["2019":].mean(axis=1), 252); show("  of these, mentions rising", X["2019":].mean(axis=1), 252); show("  difference", (X.mean(axis=1) - B.mean(axis=1))["2016-10":], 252); show("  rolling 5", chain(X), 252)
    elif mode == "luck":
        rng = np.random.default_rng(SEED); art = np.flatnonzero(np.isfinite(RAW["a28"]).any(0)); r = []
        for i in range(ND + 1):
            p = np.arange(n)
            if i: p[art] = rng.permutation(art)
            D = books(ranks(RAW, p)); r.append((i, st(chain(D), 252)["sr"], st(D["2019":].mean(axis=1), 252)["sr"])); pd.DataFrame(r, columns=["i", "roll", "mean"]).to_csv(ME / f"out/us_news_luck_{SEED}.csv", index=False)
        d = pd.DataFrame(r).to_numpy(); print("real roll", d[0, 1].round(2), "luck", d[1:, 1].mean().round(2), "+-", d[1:, 1].std().round(2), "beats", (d[1:, 1] < d[0, 1]).mean().round(2), "| real mean", d[0, 2].round(2), "luck", d[1:, 2].mean().round(2), "+-", d[1:, 2].std().round(2), "beats", (d[1:, 2] < d[0, 2]).mean().round(2))
