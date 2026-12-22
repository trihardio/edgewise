from chain import *
fs = sys.argv[1].split(","); R = pd.concat([pd.read_parquet(ME / f"data/{f}_ret.parquet") for f in fs], axis=1); I = pd.concat([pd.read_parquet(ME / f"data/{f}_inv.parquet") for f in fs], axis=1)
idx = R.index; Z = parks(idx); n = np.array(R.columns); X0, I0 = R.to_numpy(float), I.to_numpy(float); print(len(n), "versions")
for p in ("none", "rp", "gold", "third"):
    X = over(X0, I0, *Z[p])
    for how in ("calmar", "sharpe", "cagr"):
        for K in (1, 10, 40):
            r, pick = chain(X, I0, idx, how, K); show(f"{p} {how} top{K}", r)
            if K == 1 and p == "rp": print("     ", {y: n[c[0]] for y, c in pick.items() if y in (2011, 2015, 2019, 2022, 2026)})
