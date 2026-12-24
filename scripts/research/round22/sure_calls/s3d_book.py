"""The coin book as claimed: the average of all 30 settings of s3c (nothing picked), then the same at 2x costs on the 9 settings held to term with 20 coins, against random and least sure coins."""
from s3c_book import *

if __name__ == "__main__":
    R = pd.read_parquet(DATA / "s3c_books.parquet")
    a = R.mean(axis=1)["2023":"2026-12-20"]
    print("average of", R.shape[1], "settings", stat(a), "| worst day %.1f%%, green days %.0f%%, weeks %.0f%%, months %.0f%%" % (100 * a.min(), 100 * (a > 0).mean(), 100 * ((1 + a).resample("W").prod() > 1).mean(), 100 * ((1 + a).resample("ME").prod() > 1).mean()))
    a.rename("ret").rename_axis("date").to_csv(H / "returns_weak_coins_short.csv")
    C = pd.read_parquet(P / "daily_close.parquet")["binance:BTCUSDT"]
    b = C.pct_change().to_numpy()[: len(days)]
    b = pd.Series(b, days)["2023":"2026-12-20"]
    print("Bitcoin at the same swings", stat(b * a.std() / b.std()), "| correlation with Bitcoin %.2f" % a.corr(b))
    S, M = np.load(DATA / "s3c_scores.npz"), marks()
    btc = int(np.flatnonzero(coins.key == "binance:BTCUSDT")[0])
    d0 = int(np.searchsorted(days, pd.Timestamp("2022-01-01")))
    out = {}
    for h in HS:
        s = S[f"p{h}"]
        L = [t for t in range(d0, len(days)) if np.isfinite(s[t]).sum() > 60]
        top = {t: np.argsort(-np.nan_to_num(s[t], nan=-9))[:20].tolist() for t in L}
        for cap in (1.6, 9e9):
            out[f"2x {h} {cap:.0f}"] = book(M, top, h, cap, btc, cost=2.)[0]
            out[f"1x {h} {cap:.0f}"] = book(M, top, h, cap, btc)[0]
        low_ = {t: np.argsort(np.nan_to_num(s[t], nan=9))[:20].tolist() for t in L}
        print(h, "least sure, no stop", stat(book(M, low_, h, 9e9, btc)[0]), flush=True)
        for seed in range(3):
            g = np.random.default_rng(seed)
            rnd = {t: g.choice(np.flatnonzero(np.isfinite(s[t])), 20, False).tolist() for t in L}
            print(h, "random, no stop", stat(book(M, rnd, h, 9e9, btc)[0]), flush=True)
    o = pd.DataFrame(out)
    for k in ("1x", "2x"):
        print(k, "costs, average of 6", stat(o[[c for c in o if c.startswith(k)]].mean(axis=1)))
