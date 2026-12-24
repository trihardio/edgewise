"""Second go at 'this coin will do worse than Bitcoin over h days'. What changed: the model sees only where a coin stands among the coins of that day (percentile ranks), never the state
of the market, so it cannot learn four market turns by heart; a contract that was re-listed at another scale ends at its last old price; and the short has a stop.
Fill 04:00 UTC the next day. Trade: short a fixed number of coins, long the same dollars of Bitcoin; stop = the coin trades at `cap` times the entry, bought back 2% worse, Bitcoin sold that hour."""
from core import *

P = RS / "round22/picks_coins/data"
coins = pd.read_parquet(P / "coins.parquet")
days = pd.date_range("2020-01-01", "2026-12-21")
FILL, HS, CAPS = 28, (30, 90, 180), (9e9, 2.0, 1.6)


def forward():
    f = np.load(P / "hourly.npy", mmap_mode="r")
    T0 = int(days[0].timestamp())
    b = coins.iloc[int(np.flatnonzero(coins.key == "binance:BTCUSDT")[0])]
    bx = np.asarray(f[b.a:b.b])
    bo = pd.Series(bx[:, 0], np.arange(len(bx)) + (b.t0 - T0) // 3600)
    bf = pd.Series(np.cumsum(bx[:, 5].astype("f8") * bx[:, 3]), bo.index)
    hrs = np.arange(0, len(days) * 24 + 48)
    bo, bf = bo.reindex(hrs).ffill().bfill().to_numpy(), bf.reindex(hrs).ffill().fillna(0).to_numpy()
    out = {"e": np.full((len(days), len(coins)), np.nan, "f4")}
    for h in HS:
        for c in range(len(CAPS)):
            for k in ("g", "fund", "bg", "bfund", "held"):
                out[f"{k}{h}_{c}"] = np.full((len(days), len(coins)), np.nan, "f4")
    cut = {}
    for i, r in enumerate(coins.itertuples()):
        x = np.asarray(f[r.a:r.b])
        o, hi, cl, v = x[:, 0], x[:, 1], x[:, 3], x[:, 4]
        quiet = pd.Series((v == 0).astype(float)).rolling(6, min_periods=6).sum().shift(1).to_numpy() >= 6
        j = np.r_[1, o[1:] / np.maximum(cl[:-1], 1e-30)]
        bad = np.flatnonzero(quiet & ((j > 2.5) | (j < .4)))
        n = len(x) if not len(bad) else int(bad[0])
        dead = r.t0 + 3600 * len(x) < T0 + 86400 * (len(days) - 25) or len(bad) > 0
        if len(bad):
            cut[r.key] = (str(pd.Timestamp(r.t0 + 3600 * int(bad[0]), unit="s"))[:10], round(float(j[bad[0]]), 2))
        off = (r.t0 - T0) // 3600
        s = np.arange(len(days)) * 24 + FILL - off
        ok = (s >= 0) & (s < n)
        s = s[ok]
        if not len(s):
            continue
        live = v[s] > 0
        e = o[s]
        out["e"][ok, i] = np.where(live, e, np.nan)
        cf = np.r_[0, np.cumsum(x[:, 5].astype("f8") * cl)]
        rows = np.flatnonzero(ok)
        for h in HS:
            z = np.minimum(s + 24 * h, n)
            full = live & ((s + 24 * h < n) | dead)
            for c, cap in enumerate(CAPS):
                ex, px = z.copy(), np.where(z < n, o[np.minimum(z, n - 1)], cl[n - 1]) / e
                if cap < 1e9:
                    for q in np.flatnonzero(full):
                        w = hi[s[q]:z[q]] >= cap * e[q]
                        if w.any():
                            u = s[q] + int(w.argmax())
                            ex[q], px[q] = u, max(cap, o[u] / e[q]) * 1.02
                bi = np.clip(s + off, 0, len(hrs) - 1), np.clip(ex + off, 0, len(hrs) - 1)
                for k, val in (("g", px), ("fund", (cf[ex] - cf[s]) / e), ("bg", bo[bi[1]] / bo[bi[0]]), ("bfund", (bf[bi[1]] - bf[bi[0]]) / bo[bi[0]]), ("held", (ex - s) / 24)):
                    out[f"{k}{h}_{c}"][rows, i] = np.where(full, val, np.nan)
    print("re-listed at another scale, series ends there:", cut)
    return out


if __name__ == "__main__":
    fw = DATA / "s3b_fwd.npz"
    if not fw.exists():
        np.savez(fw, **forward())
    F = np.load(fw)
    Z = np.load(P / "facts_clean.npz")
    btc = int(np.flatnonzero(coins.key == "binance:BTCUSDT")[0])
    qv = pd.read_parquet(P / "daily_qv.parquet").reindex(columns=coins.key).to_numpy("f4")
    v30 = pd.DataFrame(qv).rolling(30, min_periods=10).mean().to_numpy("f4")
    C = pd.read_parquet(P / "daily_close.parquet").reindex(columns=coins.key).to_numpy("f4")
    hi = pd.DataFrame(C).rolling(365, min_periods=1).max().to_numpy("f4")
    ok = (v30 >= 2e6) & np.isfinite(F["e"]) & (Z["age"] >= 14)
    ok[:, btc] = False
    ok[np.arange(len(days)) % 5 != 0] = False
    facts = {k: Z[k] for k in Z.files} | {"from_high": C / hi - 1, "logv": v30}
    ti, ci = np.nonzero(ok)
    X = np.column_stack([pd.DataFrame(np.where(ok, v, np.nan)).rank(axis=1, pct=True).to_numpy("f4")[ti, ci] for v in facts.values()])
    X = np.column_stack([X, np.minimum(Z["age"][ti, ci], 800)]).astype("f4")
    names = [*facts, "age_days"]
    side = np.full(len(ti), .0015)
    t = days[ti]
    for h in HS:
        g, bg = F[f"g{h}_0"][ti, ci], F[f"bg{h}_0"][ti, ci]
        y = g < bg
        m = np.isfinite(g) & np.isfinite(bg)
        end = t + pd.Timedelta(days=h + 2)
        p, imp = walk(X[m], y[m].astype(int), t[m], end[m], 2022, seeds=2)
        d = pd.DataFrame(dict(t=t[m], end=end[m], p=p, hit=y[m].astype(float), coin=coins.key.to_numpy()[ci[m]], block=ti[m] // h))
        for c in range(len(CAPS)):
            q = {k: F[f"{k}{h}_{c}"][ti, ci][m] for k in ("g", "fund", "bg", "bfund", "held")}
            d[f"net{c}"] = (q["bg"] - 1) - (q["g"] - 1) + q["fund"] - q["bfund"] - side[m] * (1 + q["g"]) - .0007 * (1 + q["bg"])
            d[f"held{c}"] = q["held"]
        d["net"] = d.net0
        d = d.dropna(subset=["p", "net"])
        d.to_parquet(DATA / f"s3b_{h}.parquet")
        d.assign(net=d.net1).to_parquet(DATA / f"s3b_{h}_stop2.parquet")
        d.assign(net=d.net2).to_parquet(DATA / f"s3b_{h}_stop16.parquet")
        print(h, "rows", len(d), "facts", pd.Series(imp, names).sort_values(ascending=False).index[:10].tolist(), "base by year", (100 * d.groupby(d.t.dt.year).hit.mean()).round(0).to_dict(), flush=True)
