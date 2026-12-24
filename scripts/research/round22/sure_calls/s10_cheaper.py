"""Statement 10: 'you will be able to buy it x% cheaper within h days'. True very often. What it is worth: rest a buy order x% under today's fill price for h days and,
if it never fills, buy at the end. Saved = price paid by the buyer of today minus price paid by the patient one, as a share of today's price (both hold the same thing afterwards).
Coins: fill 04:00 UTC next day, order filled only when the price trades 0.1% through it. IDX: next open, order filled only when the low is a full tick under it."""
from core import *

if __name__ == "__main__":
    R = []
    P = RS / "round22/picks_coins/data"
    coins = pd.read_parquet(P / "coins.parquet")
    f = np.load(P / "hourly.npy", mmap_mode="r")
    days = pd.date_range("2020-01-01", "2026-12-21")
    T0 = int(days[0].timestamp())
    qv = pd.read_parquet(P / "daily_qv.parquet").reindex(columns=coins.key).to_numpy("f4")
    v30 = pd.DataFrame(qv).rolling(30, min_periods=10).mean()
    top = (v30.rank(axis=1, ascending=False) <= 100).to_numpy()
    Z = np.load(P / "facts_clean.npz")
    want = ("vol30", "ret7", "ret30", "ret90", "high20", "high90", "fund7", "age", "range7", "size")
    facts = {k: Z[k] for k in want}
    rows = []
    for i, r in enumerate(coins.itertuples()):
        x = np.asarray(f[r.a:r.b])
        n = len(x)
        d = np.arange(0, len(days), 3)
        s = (T0 - r.t0) // 3600 + d * 24 + 28
        ok = (s >= 0) & (s < n - 24 * 31) & top[d, i]
        d, s = d[ok], s[ok]
        for u, q in zip(d, s):
            if x[q, 4] <= 0:
                continue
            e = x[q, 0]
            lo = np.minimum.accumulate(x[q:q + 720, 2])
            rows.append((i, u, lo[167] / e, lo[719] / e, x[q + 168, 0] / e, x[q + 720, 0] / e))
    a = np.array(rows, "f8")
    ci, ti = a[:, 0].astype(int), a[:, 1].astype(int)
    X = np.column_stack([v[ti, ci] for v in facts.values()]).astype("f4")
    t = days[ti]
    for h, lo, en in ((7, a[:, 2], a[:, 4]), (30, a[:, 3], a[:, 5])):
        for g in (.01, .03, .05, .10):
            y = lo < (1 - g) * .999
            p, _ = walk(X, y.astype(int), t, t + pd.Timedelta(days=h + 2), 2022, seeds=1)
            d = pd.DataFrame(dict(t=t, end=t + pd.Timedelta(days=h + 2), p=p, hit=y.astype(float), net=np.where(y, g, 1 - en), block=ti // h)).dropna(subset=["p"])
            stem = f"s10_coin_{h}_{int(100 * g)}"
            d.to_parquet(DATA / f"{stem}.parquet")
            R.append(stem)
    print(R)
    D = RS / "round22/picks_idx/data"
    dd = pd.to_datetime(np.load(D / "days.npy"))
    k = dd >= "2009-01-01"
    dd = dd[k]
    O, L_, C, Rw, V = (np.load(D / f"{q}.npy", mmap_mode="r")[:, k].T.astype("f4") for q in "OLCRV")
    v20 = pd.DataFrame(np.nan_to_num(Rw * V)).rolling(20).mean().to_numpy()
    Cf = pd.DataFrame(C).ffill(limit=60)
    lr = np.log(Cf / Cf.shift(1))
    fx = [lr.rolling(20).std(), lr.rolling(60, min_periods=30).std(), Cf / Cf.shift(5) - 1, Cf / Cf.shift(20) - 1, Cf / Cf.shift(60) - 1, Cf / Cf.rolling(250, min_periods=60).max() - 1]
    ok = (v20 >= 1e9) & np.isfinite(C)
    ok[np.arange(len(dd)) % 3 != 0] = False
    ti, ci = np.nonzero(ok)
    m = ti + 22 < len(dd)
    ti, ci = ti[m], ci[m]
    e = O[ti + 1, ci]
    m = np.isfinite(e) & (e > 0)
    ti, ci, e = ti[m], ci[m], e[m]
    X = np.column_stack([q.to_numpy()[ti, ci] for q in fx]).astype("f4")
    tick = np.select([Rw[ti, ci] < 200, Rw[ti, ci] < 500, Rw[ti, ci] < 2000, Rw[ti, ci] < 5000], [1, 2, 5, 10], 25) / Rw[ti, ci]
    lo = np.full(len(ti), np.inf)
    Cn = Cf.to_numpy()
    for u in range(1, 21):
        lo = np.fmin(lo, L_[ti + u, ci])
        if u in (5, 20):
            en = np.where(np.isfinite(O[ti + u + 1, ci]), O[ti + u + 1, ci], Cn[ti + u, ci]) / e
            for g in (.01, .03, .05):
                y = lo / e < (1 - g - tick)
                p, _ = walk(X, y.astype(int), dd[ti], dd[ti + u + 1], 2013, seeds=1)
                d = pd.DataFrame(dict(t=dd[ti], end=dd[ti + u + 1], p=p, hit=y.astype(float), net=np.where(y, g, 1 - en), block=ti // u)).dropna(subset=["p"])
                d.to_parquet(DATA / f"s10_idx_{u}_{int(100 * g)}.parquet")
