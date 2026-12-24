"""The coin statement as a book: every day short the n coins surest to do worse than Bitcoin (refit each January, all days scored), long the same dollars of Bitcoin.
A position is a fixed number of coins, held `hold` days or until the price is `cap` times the entry (hourly highs, bought back 2% worse). One account, 1/hold of it opened a day.
Costs a side 0.15% coins, 0.07% Bitcoin, real funding on both legs. Luck: random coins of the same list, and coins from the unsure end."""
from s3b_coins import *


def marks():
    fw = DATA / "s3c_marks.npz"
    if fw.exists():
        return {k: v for k, v in np.load(fw).items()}
    f = np.load(P / "hourly.npy", mmap_mode="r")
    T0 = int(days[0].timestamp())
    M = {k: np.full((len(days) + 1, len(coins)), np.nan, "f8") for k in ("p", "hi", "fu")}
    for i, r in enumerate(coins.itertuples()):
        x = np.asarray(f[r.a:r.b])
        off = (r.t0 - T0) // 3600
        s = np.arange(len(days) + 1) * 24 + 4 - off                      # 04:00 UTC of each calendar day
        ok = (s >= 0) & (s < len(x))
        q = s[ok]
        M["p"][ok, i] = np.where(x[q, 4] > 0, x[q, 0], np.nan)
        cf = np.r_[0, np.cumsum(x[:, 5].astype("f8") * x[:, 3])]
        e = np.minimum(q + 24, len(x))
        M["fu"][ok, i] = cf[e] - cf[q]                                   # dollars a coin paid by a long over the next 24 hours
        w = np.lib.stride_tricks.sliding_window_view(np.pad(x[:, 1], (0, 24), constant_values=-np.inf), 24)
        M["hi"][ok, i] = w[q].max(1)
    np.savez(fw, **M)
    return M


def book(M, pick, hold, cap, btc, cost=1., gross=1.):
    """pick: day -> list of coins, decided on the close of day d, filled 04:00 UTC of day d+1. Returns daily returns stamped on the day they end."""
    p, hi, fu = M["p"], M["hi"], M["fu"]
    last = pd.DataFrame(p).ffill().to_numpy()
    n = len(p)
    eq, out, pos, tr = 1., np.zeros(n), [], []
    cs, cb = .0015 * cost, .0007 * cost
    for t in range(n - 1):
        pl = 0.
        for c in pick.get(t - 1, []):                                    # open at 04:00 of day t
            if np.isfinite(p[t, c]) and np.isfinite(p[t, btc]):
                w = eq * gross / hold / len(pick[t - 1])
                pos.append([c, w, p[t, c], p[t, btc], t, 0.])
                pl -= w * (cs + cb)
        keep = []
        for q in pos:
            c, w, e, b, t0, a = q
            old, new = last[t, c], last[t + 1, c]
            stop = hi[t, c] >= cap * e
            if stop:
                new = max(cap * e, p[t, c] if np.isfinite(p[t, c]) else 0) * (1 + .02 * cost)
            g = -(new - old) / e + np.nan_to_num(fu[t, c]) / e + (last[t + 1, btc] - last[t, btc]) / b - np.nan_to_num(fu[t, btc]) / b
            done = stop or t + 1 - t0 >= hold or not np.isfinite(p[t + 1, c])
            if done:
                g -= cs * new / e + cb * last[t + 1, btc] / b
            q[5] = a + g
            pl += w * g
            tr.append((t0, c, q[5])) if done else keep.append(q)
        pos = keep
        out[t + 1] = pl / eq
        eq += pl
    return pd.Series(out[:-1], days), tr


def stat(s, a="2023", b="2026-12-20"):
    s = s[a:b]
    c = (1 + s).cumprod()
    y = (1 + s).groupby(s.index.year).prod() - 1
    return f"{100 * (c.iloc[-1] ** (365 / len(s)) - 1):6.1f}% Sh {s.mean() / s.std() * 365 ** .5:5.2f} fall {100 * (c / c.cummax() - 1).min():6.1f} | " + " ".join(f"{k % 100}:{100 * v:.0f}" for k, v in y.items())


if __name__ == "__main__":
    F = np.load(DATA / "s3b_fwd.npz")
    Z = np.load(P / "facts_clean.npz")
    btc = int(np.flatnonzero(coins.key == "binance:BTCUSDT")[0])
    qv = pd.read_parquet(P / "daily_qv.parquet").reindex(columns=coins.key).to_numpy("f4")
    v30 = pd.DataFrame(qv).rolling(30, min_periods=10).mean().to_numpy("f4")
    C = pd.read_parquet(P / "daily_close.parquet").reindex(columns=coins.key).to_numpy("f4")
    hi_ = pd.DataFrame(C).rolling(365, min_periods=1).max().to_numpy("f4")
    ok = (v30 >= 2e6) & np.isfinite(F["e"]) & (Z["age"] >= 14)
    ok[:, btc] = False
    ti, ci = np.nonzero(ok)
    sp = DATA / "s3c_scores.npz"
    if not sp.exists():
        facts = {k: Z[k] for k in Z.files} | {"from_high": C / hi_ - 1, "logv": v30}
        X = np.empty((len(ti), len(facts) + 1), "f4")
        for i, v in enumerate(facts.values()):
            X[:, i] = pd.DataFrame(np.where(ok, v, np.nan)).rank(axis=1, pct=True).to_numpy("f4")[ti, ci]
        X[:, -1] = np.minimum(Z["age"][ti, ci], 800)
        S = {}
        for h in HS:
            g, bg = F[f"g{h}_0"][ti, ci], F[f"bg{h}_0"][ti, ci]
            good = np.isfinite(g) & np.isfinite(bg)
            y = np.where(good, g < bg, 0).astype(int)
            pr, _ = walk(X, y, days[ti], days[ti] + pd.Timedelta(days=h + 2), 2022, seeds=2, fit=good & (ti % 5 == 0))
            m = np.full(ok.shape, np.nan, "f4")
            m[ti, ci] = pr
            S[f"p{h}"] = m
        np.savez(sp, **S)
    S = np.load(sp)
    M = marks()
    R, rows = {}, []
    rng = np.random.default_rng(3)
    d0 = int(np.searchsorted(days, pd.Timestamp("2022-01-01")))
    for h in HS:
        s = S[f"p{h}"]
        for n in (10, 20):
            top = {t: np.argsort(-np.nan_to_num(s[t], nan=-9))[:n].tolist() for t in range(d0, len(days)) if np.isfinite(s[t]).sum() > 3 * n}
            for hold in sorted({30, h}):
                for cap in (1.6, 2.0, 9e9):
                    r, tr = book(M, top, hold, cap, btc)
                    k = f"p{h} n{n} hold{hold} cap{cap if cap < 1e9 else 'none'}"
                    R[k] = r
                    w = np.array([x[2] for x in tr if x[0] >= d0 + 365])
                    print(f"{k:28}", stat(r), f"| trades won {100 * (w > 0).mean():.0f}% avg {100 * w.mean():.1f}%", flush=True)
    R = pd.DataFrame(R)
    R.to_parquet(DATA / "s3c_books.parquet")
    for nm, sign in (("random coins", 0), ("every coin", 2), ("least sure 20", 1)):
        for h, hold in ((90, 90), (30, 30)):
            s = S[f"p{h}"]
            pick = {}
            for t in range(d0, len(days)):
                c = np.flatnonzero(np.isfinite(s[t]))
                if len(c) > 60:
                    pick[t] = rng.choice(c, 20, False).tolist() if sign == 0 else c[np.argsort(s[t][c])[:20]].tolist() if sign == 1 else c.tolist()
            r, _ = book(M, pick, hold, 2.0, btc)
            print(f"{nm:14} hold {hold} cap 2 ", stat(r), flush=True)
