from lib import *
X = pd.read_parquet(D / "zoo1.parquet"); F = pd.read_parquet(D / "facts.parquet"); st = F.corr90.rolling(730, min_periods=180).rank(pct=True).shift(1); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret
for k in ("illiq", "small", "carry14", "alt:buydrop", "taker7", "alt-btc hold"):
    x = X[k]["2020-09":]; h = st.reindex(x.index)
    print(f"{k:12}", "high:", {y: (round(100 * g.sum(), 1), len(g)) for y, g in x[h > 2 / 3].groupby(x[h > 2 / 3].index.year)}, "| rest:", {y: round(100 * g.sum(), 1) for y, g in x[~(h > 2 / 3)].groupby(x[~(h > 2 / 3)].index.year)})
i = X["illiq"]["2020-09":]; h = st.reindex(i.index)
for a, b in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1)): g = i[(h > a) & (h <= b)]; print("illiq fifth", b, round(stat(g)["sr"], 2), round(stat(g["2024":])["sr"], 2), len(g))
z = pd.DataFrame({c: [stat(X[c]["2020-09":"2023"][st["2020-09":"2023"] > 2 / 3])["sr"], stat(X[c]["2024":][st["2024":] > 2 / 3])["sr"]] for c in X}).T; print("does the high-state ranking persist? rank corr", z.corr("spearman").iloc[0, 1].round(2)); z = pd.DataFrame({c: [stat(X[c]["2020-09":"2023"])["sr"], stat(X[c]["2024":])["sr"]] for c in X}).T; print("all days ranking", z.corr("spearman").iloc[0, 1].round(2))
