"""Exchange drain without the narrow choice: the best half (45) and all 90 versions netted. Years, 2x cost, alpha, without Bybit, without best days."""
from drain import *
from drain import SC, SQ
coins, q, u = load(); s, r, f, ok = market(coins)
def alpha(n, W):
    prev = lambda a: np.vstack([a[:1] * np.nan, a[:-1]]); okp = prev(ok) == 1; v = SQ[[f"{c}USDT" for c in coins]].to_numpy("float64"); lr = np.log(s / prev(s))
    x = pd.DataFrame({"y": n, "btc": SC["BTCUSDT"].pct_change().to_numpy(), "alts": pd.DataFrame(np.where(okp, r, np.nan)).mean(axis=1).to_numpy()}, D)
    for nm, z in {"mom30": roll(lr, 30, "sum", 25), "mom90": roll(lr, 90, "sum", 80), "lowvol": -roll(lr, 30, "std", 25), "size": roll(v, 30, "median", 20), "carry": -roll(f, 14, "mean", 10)}.items(): x[nm] = book(sleeve(target(z, ok)[0], 21), r, f, 0)[0]
    x = x.loc["2024-01-01":].fillna(0); A = np.column_stack([np.ones(len(x)), x.drop(columns="y")]); b = np.linalg.lstsq(A, x["y"], rcond=None)[0]; Z = A * (x["y"].to_numpy() - A @ b)[:, None]; G = Z.T @ Z
    for k in range(1, 22): g = Z[k:].T @ Z[:-k]; G += (1 - k / 22) * (g + g.T)
    iA = np.linalg.inv(A.T @ A); return round(b[0] * 36500, 1), round(b[0] / np.sqrt((iA @ G @ iA)[0, 0]), 2)
for nm, ex in (("eight exchanges", None), ("without Bybit", [e for e in EX if e != "bybit"])):
    V = versions(q, u, ok, ex); n_all = len(V) * 3
    for top in (n_all // 2, n_all):
        (n, g, c, fu), W, p, _ = chain(V, r, f, top=top); n2 = book(W, r, f, .003)[0]; z = pd.Series(n, D).loc["2024-01-01":]; w = (1 + z).resample("W").prod() - 1
        print(f"{nm}, best {top} of {n_all}:", st(n), "gross", st(g)["cagr"], "| 2x", st(n2)["cagr"], st(n2)["sh"], "| alpha, t", alpha(n, W), "| weekly t", round(w.mean() / w.std() * len(w) ** .5, 2), "| without best 10 days", st(np.where(D.isin(z.nlargest(10).index), 0, n))["cagr"],
              "| exposure", round(np.abs(W[D >= "2024-01-01"]).sum(1).mean(), 2), "| Q4 2026", round(100 * ((1 + z["2026-10-01":]).prod() - 1), 1), flush=True)
        if ex is None: z.rename_axis("date").rename("ret").to_csv(H / f"returns_exchange_drain_{'half' if top < n_all else 'all'}.csv")
