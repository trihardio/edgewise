from rv import *
# how much of the claim rests on the menu written after the fact: undo one hindsight choice at a time in the rolling chain
ret = pd.read_parquet("data/cells.parquet"); sh = lambda d: d.mean() / d.std() * 365 ** .5; T = pd.read_parquet("data/trend.parquet").to_numpy()
def chain(names, n=10):
    W = np.zeros((len(idx), len(cols)), "float32")
    for y in range(2022, 2027):
        cut = pd.Timestamp(f"{y}-01-01", tz="UTC"); a = sh(ret.loc["2020-09":, names][lambda x: x.index < cut]).nlargest(n).index
        sel = (idx >= cut - pd.Timedelta(days=1)) & (idx < cut.replace(year=y + 1) - pd.Timedelta(days=1)); W[sel] = sum(np.load(S + k + ".npy")[sel] for k in a) / len(a)
    return W.astype(float)
nm = lambda s: [c for c in ret if int(c[0]) in s]
live = np.load(S + "0a0.2x.npy").astype(float)
for tag, W in (("live book (round 17)", live), ("live book + trend", live + T), ("only the live fact set, 10 best cells", chain(nm([0]))), ("no OI / crowd facts", chain(nm([0, 1, 2]))), ("no OI / crowd facts + trend", chain(nm([0, 1, 2])) + T), ("1 best cell", chain(list(ret), 1)), ("30 best cells", chain(list(ret), 30))):
    for c in (1, 2): f = simulate(W, "2022-01-01", cmult=c); print(tag, f"{c}x", stats(f.ret), flush=True)
rng = np.random.default_rng(5); w = np.zeros(200)
for i in range(200):       # random ten cells a year: is the yearly chooser worth anything?
    w[i] = stats(pd.concat([ret.loc[str(y), rng.choice(ret.columns, 10, False)].mean(axis=1) for y in range(2022, 2027)]))["cagr"]
print("random ten cells a year, no trend: cagr mean", w.mean().round(1), "5-95%", np.percentile(w, [5, 95]).round(1))
for y in range(2022, 2027): print(y, "spread of ten-cell books", np.percentile([100 * ((1 + ret.loc[str(y), rng.choice(ret.columns, 10, False)].mean(axis=1)).prod() - 1) for _ in range(300)], [5, 50, 95]).round(0))
