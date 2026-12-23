from book import *
E = load(); print("events", len(E)); pick, info = choose(E); a = Y0[2015]
for y in (2015, 2017, 2020, 2023, 2026, 2027): print(y, sorted(pick[((2.5, .02), y)])[:30])
x = info[2027].sort_values("t").tail(30).round(3); print(x.to_string())
B = {}; G = {}
for b in BARS:
    for h in HOLDS: B[(b, h)], G[(b, h)], tr = run(E, pick, b, h); tr.to_parquet(HH / f"tr_{b[0]}_{b[1]}_{h}.parquet"); print(b, h, stats(B[(b, h)][a:]), "gross", round(G[(b, h)][a:].mean(), 2), "trades", len(tr), flush=True)
c, ch = chain(B); print("CHAIN", stats(c[a:]), years(c)); print(ch); np.savez(HH / "mine.npz", chain=c, **{f"{b[0]}_{b[1]}_{h}": B[(b, h)] for b, h in B})
L = pd.read_csv(Path(__file__).parents[1] / "us_text/returns_paper_sellers.csv", parse_dates=["date"]).set_index("date").ret; m = pd.Series(c, pd.DatetimeIndex(days)); j = pd.concat([L, m], axis=1).dropna(); print("LAB", stats(L.values), "corr daily", round(j.corr().iloc[0, 1], 2), "from 2017", round(j[j.index >= "2017"].corr().iloc[0, 1], 2))
print("lab years", " ".join(f"{y} {100 * (np.prod(1 + g) - 1):.1f}" for y, g in L.groupby(L.index.year)))
