from idx_book import *
B = Book(); F, f = B.q["F"], B.fam; g = lambda *n: np.any([F[f.index(x)] for x in n], 0)
sets = {"all": g(*f), "bad": g(*[x for x in f if x not in ("52w", "rl")]), "brk": g("turtle", "squeeze", "52w", "rl"), "pull": g("calm", "elliott", "gapdn"), "nopdh": g(*[x for x in f if x != "pdh"]), "vote2": g(*f) & (B.q["R_votes"] >= 1.9), "vote3": g(*f) & (B.q["R_votes"] >= 2.9), "RND": B.q["rnd"]}
rows, R = [], {}
for (m, e, N, k, gt) in itertools.product(sets, ("t60tr3", "t126ma100", "t250ma200", "t250ma100"), (5, 10, 20), ("resmom", "mom", "lowvol", "votes", "val"), ("none", "bull")):
    if m == "RND" and k == "votes": continue
    r = B.run(sets[m], e, N, k, gt); R[(m, e, N, k, gt)] = r; x = r["2005":]; rows.append((m, e, N, k, gt, *st(x["2005":"2014"]).values(), *st(x["2015":"2019"]).values(), *st(x["2020":]).values()))
pd.DataFrame({"|".join(map(str, k)): v for k, v in R.items()}).astype("float32").to_parquet(HERE / "data/idx_grid.parquet")
d = pd.DataFrame(rows, columns="set exit N rank gate c1 s1 d1 c2 s2 d2 c3 s3 d3".split()); d.to_csv(HERE / "data/idx_grid.csv", index=False)
for k in ("set", "exit", "N", "rank", "gate"): print(d[d.set != "RND"].groupby(k)[["c1", "s1", "d1", "c2", "s2", "d2", "c3", "s3", "d3"]].median().round(2).to_string() if k != "set" else d.groupby(k)[["c1", "s1", "d1", "c2", "s2", "d2", "c3", "s3", "d3"]].median().round(2).to_string())
