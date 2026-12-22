import sys, time; from book import *
for s in sys.argv[1:]:
    D = load(s); F = features(D); t = time.time()
    if s == "off": R = grid(D, F, "2021-03-01"); fst = 2022
    else: R = grid(D, F); fst = 2008
    R.columns = ["|".join(map(str, c)) for c in R.columns]; R.to_parquet(ME / f"data/grid_{s}.parquet")
    x, p = chain(R, fst); stats(x, s); stats(R.mean(axis=1)[lambda z: z.index.year >= fst], s + " mean of 144")
    print(round(time.time() - t), "s", {y: v[:2] for y, v in p.items() if y % 4 == 0})
    ex = pd.Series(F["cand"].sum(1), pd.DatetimeIndex(D["days"])); print(ex.groupby(ex.index.year).mean().round(1).to_dict())
