"""Statement 3: 'this coin will do worse than Bitcoin over the next h days' and 'will be lower'. All perpetuals that ever traded, dead ones sold at their last price.
Signal at the UTC close of day t, fill at 04:00 UTC the next day. Trade behind it: short the coin (a fixed number of coins, never resized) and buy the same dollars of Bitcoin, real funding, fees."""
from core import *

P = RS / "round22/picks_coins/data"
coins = pd.read_parquet(P / "coins.parquet")
days = pd.date_range("2020-01-01", "2026-12-21")
FILL = 28


def forward(hs):
    """price at the fill, and h days later: price ratio, funding a short collects as a share of the first notional, highest price on the way."""
    f = np.load(P / "hourly.npy", mmap_mode="r")
    T0 = int(days[0].timestamp())
    out = {k: np.full((len(days), len(coins)), np.nan, "f4") for k in ["e", *(f"{a}{h}" for a in ("g", "fund", "hi") for h in hs)]}
    for i, r in enumerate(coins.itertuples()):
        x = np.asarray(f[r.a:r.b])
        n = len(x)
        s = (T0 - r.t0) // 3600 + np.arange(len(days)) * 24 + FILL
        ok = (s >= 0) & (s < n)
        s = s[ok]
        if not len(s):
            continue
        live = x[s, 4] > 0
        e = x[s, 0]
        out["e"][ok, i] = np.where(live, e, np.nan)
        cf = np.r_[0, np.cumsum(x[:, 5].astype("f8") * x[:, 3])]
        dh = pd.Series(x[:, 1])
        for h in hs:
            z = s + 24 * h
            done = (z < n) | (r.t0 + 3600 * n < T0 + 86400 * (len(days) - 25))
            q = live & done
            out[f"g{h}"][ok, i] = np.where(q, np.where(z < n, x[np.minimum(z, n - 1), 0], x[n - 1, 3]) / e, np.nan)
            out[f"fund{h}"][ok, i] = np.where(q, (cf[np.minimum(z, n)] - cf[s]) / e, np.nan)
            m = dh[::-1].rolling(24 * h, min_periods=1).max()[::-1].to_numpy()
            out[f"hi{h}"][ok, i] = np.where(q, m[s] / e, np.nan)
    return out


if __name__ == "__main__":
    hs = (30, 90, 180)
    fw = DATA / "s3_fwd.npz"
    if not fw.exists():
        np.savez(fw, **forward(hs))
    F = np.load(fw)
    Z = np.load(P / "facts_clean.npz")
    btc = int(np.flatnonzero(coins.key == "binance:BTCUSDT")[0])
    size = Z["size"]
    qv = pd.read_parquet(P / "daily_qv.parquet").reindex(columns=coins.key).to_numpy("f4")
    v30 = pd.DataFrame(qv).rolling(30, min_periods=10).mean().to_numpy("f4")
    C = pd.read_parquet(P / "daily_close.parquet").reindex(columns=coins.key).to_numpy("f4")
    b = pd.Series(C[:, btc])
    mk = np.c_[b.pct_change(30), b.pct_change(90), b / b.rolling(200, min_periods=100).mean() - 1, b.pct_change().rolling(30).std()].astype("f4")
    r30 = C / np.vstack([np.full((30, C.shape[1]), np.nan, "f4"), C[:-30]]) - 1
    mk = np.c_[mk, np.nanmean(r30 > 0, axis=1), np.nanmedian(r30, axis=1) - mk[:, 0]].astype("f4")
    hi = pd.DataFrame(C).rolling(365, min_periods=1).max().to_numpy("f4")
    ok = (v30 >= 2e6) & np.isfinite(F["e"]) & (Z["age"] >= 14)
    ok[:, btc] = False
    names = list(Z.files)
    ti, ci = np.nonzero(ok)
    keep = ti % 5 == 0
    ti, ci = ti[keep], ci[keep]
    X = np.column_stack([Z[k][ti, ci] for k in names] + [C[ti, ci] / hi[ti, ci] - 1, np.log10(v30[ti, ci]), coins.exchange.eq("bybit").to_numpy()[ci], *mk[ti].T]).astype("f4")
    names += ["from_high", "logv", "bybit", "btc30", "btc90", "btc200", "btcvol", "breadth", "alts30"]
    print("rows", len(ti), "coins", len(np.unique(ci)), "of them with a last print before December:", int((pd.to_datetime((coins.t0 + 3600 * (coins.b - coins.a)).to_numpy()[np.unique(ci)], unit="s") < "2026-11-25").sum()))
    R, imps = [], {}
    for h in hs:
        gc, gb = F[f"g{h}"][ti, ci], F[f"g{h}"][ti, btc]
        side = np.where(coins.cls.to_numpy()[ci] == "major", .0007, .0015) if "cls" in coins else np.full(len(ti), .0015)
        fund = F[f"fund{h}"][ti, ci]
        pair = (gb - 1) - (gc - 1) + fund - F[f"fund{h}"][ti, btc] - side * (1 + gc) - .0007 * (1 + gb)
        solo = -(gc - 1) + fund - side * (1 + gc)
        t = days[ti]
        end = t + pd.Timedelta(days=h + 2)
        for nm, y, net in ((f"worse than Bitcoin, {h} days", gc < gb, pair), (f"lower in {h} days", gc < 1, solo)):
            m = np.isfinite(gc) & np.isfinite(gb) & np.isfinite(net)
            p, imp = walk(X[m], y[m].astype(int), t[m], end[m], 2022, seeds=1)
            d = pd.DataFrame(dict(t=t[m], end=end[m], p=p, hit=y[m].astype(float), net=net[m], earn=(net[m] > 0).astype(float), coin=coins.key.to_numpy()[ci[m]], block=ti[m] // h, hi=F[f"hi{h}"][ti, ci][m])).dropna(subset=["p"])
            d.to_parquet(DATA / f"s3_{'pair' if 'Bit' in nm else 'solo'}_{h}.parquet")
            R += curve(d, 2023, name=nm)[0]
            imps[nm] = pd.Series(imp, names).sort_values(ascending=False).index[:8].tolist()
            print(nm, imps[nm], flush=True)
    table(R)
    pd.DataFrame(R).to_csv(DATA / "s3.csv", index=False)
