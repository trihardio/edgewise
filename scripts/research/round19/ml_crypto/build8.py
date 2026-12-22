"""8-hour panel. Row t (00, 08, 16 UTC) knows bars that closed by t; fills are the open of hour t (`o0`) or one hour later (`o1`).

data/p8.npz: o0, o1 (steps x coins), f0, f1 (funding paid from this fill to the next). data/x8.parquet: hourly facts, one row per
coin-step, only while the coin is in the flow book's top 100 on the last closed UTC day. data/state8.parquet: market state.
"""
from base import *
SRC = ME.parents[1] / "round16/p2_data/binance"
PREM = ME.parents[3] / "data/cache/binance_vision/premium_1h"


def feats(d, mk, btc, pr, fr):
    c, o, h, l = d.close, d.open, d.high, d.low
    r = np.log(c).diff().clip(-.7, .7)
    q = d.quote_volume
    sf = (2 * d.taker - 1) * q
    s = lambda x, n: x.rolling(n, min_periods=int(n * .8)).sum()  # noqa: E731
    v168 = r.rolling(168, min_periods=120).std()
    beta = r.rolling(336, min_periods=200).cov(mk) / mk.rolling(336, min_periods=200).var()
    e = r - beta.shift(1) * mk
    F = {f"r{n}": s(r, n) / v168 / n ** .5 for n in (1, 4, 8, 24, 72, 168)}
    F |= {f"e{n}": s(e, n) / v168 / n ** .5 for n in (8, 24, 72, 168)}
    F |= {f"fl{n}": s(sf, n) / s(q, n) for n in (1, 4, 8, 24, 72, 168)}
    F["fl_diff"] = F["fl24"] - F["fl168"]
    F["fl_us"], F["flow_eff"] = s(sf.where(d.index.hour >= 13, 0), 72) / s(q, 72), s(r, 24) / (F["fl24"].abs() + .02)
    F["corr_fr72"] = r.rolling(72, min_periods=50).corr(sf / q.rolling(168, min_periods=100).mean())
    F["v24"], F["v24_168"], F["v168"] = r.rolling(24, min_periods=20).std(), r.rolling(24, min_periods=20).std() / v168, v168
    F["shock1"], F["shock8"], F["shock24"] = (np.log(s(q, n) / n / q.rolling(720, min_periods=400).mean()) for n in (1, 8, 24))
    for n in (8, 24, 168):
        hi, lo = h.rolling(n, min_periods=int(n * .8)).max(), l.rolling(n, min_periods=int(n * .8)).min()
        F[f"pos{n}"] = ((c - lo) / (hi - lo)).where(hi > lo)
    F["max24"], F["min24"] = r.rolling(24, min_periods=20).max() / v168, r.rolling(24, min_periods=20).min() / v168
    F["skew168"] = r.rolling(168, min_periods=120).skew()
    F["ac168"] = r.rolling(168, min_periods=120).corr(r.shift(1))
    F["amihud"] = s(r.abs(), 168) / s(q, 168)
    r8 = s(e, 8) / v168                                                            # same upcoming 8h block on earlier days
    F["season7"], F["season28"] = (sum(r8.shift(24 * k - 8) for k in range(1, n + 1)) / n for n in (7, 28))
    F["lag_mkt"] = beta * s(mk, 4) / v168 - s(r, 4) / v168                         # what the market did and this coin has not yet
    F["lag_btc"] = r.rolling(336, min_periods=200).corr(btc.shift(1))
    F["beta"], F["r2"] = beta, r.rolling(336, min_periods=200).corr(mk)
    if pr is not None:
        pr = pr.reindex(d.index)
        F["pm1"], F["pm8"], F["pm24"] = pr, pr.rolling(8, min_periods=6).mean(), pr.rolling(24, min_periods=18).mean()
        F["pm_chg"] = F["pm8"] - pr.rolling(168, min_periods=100).mean()
    if fr is not None:
        F["fr_last"] = fr.reindex(d.index.union(fr.index)).ffill(limit=30).reindex(d.index).shift(-1)      # stamp at t is known at t
        F["fr_last"] = F["fr_last"].where(d.index.hour % 8 == 7)
    return pd.DataFrame(F).astype(np.float32)


if __name__ == "__main__":
    P = Panel(); H = pd.date_range("2020-01-01", "2026-11-30 23:00", freq="h", tz="UTC"); G = H[::8]
    syms = [k.split(":")[1] for k in P.cols]
    U = (P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna()).to_numpy()                      # row d: known at the end of day d
    day = P.idx.get_indexer(G.floor("D") - pd.Timedelta(days=1))
    # market: equal-weight return of the coins in the top 100, hour by hour
    num, den = np.zeros(len(H)), np.zeros(len(H))
    hd = P.idx.get_indexer(H.floor("D") - pd.Timedelta(days=1))
    rd = lambda s, c=None: pd.read_parquet(SRC / f"1h/{s}.parquet", columns=c)  # noqa: E731
    for j, s in enumerate(syms):
        if not U[:, j].any():
            continue
        r = rd(s, ["close"]).close.reindex(H).pct_change(fill_method=None).clip(-.5, .5).to_numpy()
        m = (hd >= 0) & U[hd, j] & np.isfinite(r)
        num[m] += r[m]; den[m] += 1
    mk = pd.Series(np.where(den >= 10, num / np.maximum(den, 1), np.nan), H)
    btc = np.log(rd("BTCUSDT", ["close"]).close.reindex(H)).diff()
    A = {k: np.full((len(G), len(syms)), np.nan, np.float32) for k in ("o0", "o1")} | {k: np.zeros((len(G), len(syms)), np.float32) for k in ("f0", "f1")}
    X = []
    for j, s in enumerate(syms):
        if not U[:, j].any():
            continue
        d = rd(s).reindex(H)
        a, b = d.close.first_valid_index(), d.close.last_valid_index()
        d = d.loc[a:b]
        c = d.close.ffill()
        o = d.open.fillna(c.shift(1))
        A["o0"][:, j] = o.reindex(G); A["o1"][:, j] = o.shift(-1).reindex(G)
        last = G.searchsorted(b, "right") - 1                                       # the last bar's close is the exit of a coin that dies
        if last + 1 < len(G):
            A["o0"][last + 1, j] = A["o1"][last + 1, j] = c.iloc[-1]
        f = SRC / f"funding/{s}.parquet"
        fr = None
        if f.exists():
            fr = pd.read_parquet(f).rate
            fr.index = pd.DatetimeIndex(fr.index).round("min"); fr = fr[~fr.index.duplicated()]
            for k, off in (("f0", 0), ("f1", 1)):                                   # a stamp exactly at the fill belongs to the position before it
                q = G.searchsorted(fr.index - pd.Timedelta(hours=off), "left") - 1
                ok = (q >= 0) & (q < len(G)); np.add.at(A[k][:, j], q[ok], fr.to_numpy(np.float32)[ok])
        p = PREM / f"{s}.parquet"
        pr = pd.read_parquet(p, columns=["p_close"]).p_close if p.exists() else None
        if pr is not None:
            pr = pr[~pr.index.duplicated()]
        k = np.nonzero((day >= 0) & U[day, j] & (G > a) & (G <= b))[0]
        F = feats(d, mk.reindex(d.index), btc.reindex(d.index), pr, fr).reindex(G[k] - pd.Timedelta(hours=1))
        F.insert(0, "t", k.astype(np.int16)); F.insert(1, "s", np.int16(j)); F.insert(2, "d", day[k].astype(np.int16))
        X.append(F.reset_index(drop=True))
    X = pd.concat(X, ignore_index=True).sort_values(["t", "s"], ignore_index=True).replace([np.inf, -np.inf], np.nan)
    np.savez(ME / "data/p8.npz", **A)
    M = pd.DataFrame({"mk": mk, "btc": btc})
    st = pd.DataFrame({f"{c}_{n}": M[c].rolling(n, min_periods=n // 2).sum() for c in M for n in (8, 24, 168, 720)})
    st["btcv"], st["mkv"] = btc.rolling(168, min_periods=100).std(), mk.rolling(168, min_periods=100).std()
    st = st.reindex(G - pd.Timedelta(hours=1)); st.index = G
    g = X.groupby("t")
    st["disp"], st["mfund"], st["mpos"], st["mfl"] = (z.reindex(range(len(G))).to_numpy() for z in (g.r24.std(), g.fr_last.mean(), g.pos168.mean(), g.fl24.mean()))
    st.astype(np.float32).to_parquet(ME / "data/state8.parquet")
    num = [c for c in X if c not in ("t", "s", "d")]
    X["v168raw"] = X.v168
    for c in num:                                                                    # centred rank among the coins of that step
        X[c] = (g[c].rank(pct=True) - .5).astype(np.float32)
    X.to_parquet(ME / "data/x8.parquet")
    print(X.shape, G[X.t.min()], G[X.t.max()], (X[num].isna().mean() * 100).round(1).loc[lambda t: t > 3].to_dict())
