"""Statement 1: 'closes inside this range' and 'will not close below this floor', h sessions from now. Split conformal on returns scaled by their own volatility.
Recipe (which volatility, which memory; 12 of them) chosen each January by the interval score of earlier years. Prints the stated level against what happened."""
from core import *

IDXD = RS / "round22/picks_idx/data"


def vols(r):
    r = r.astype("f4") if r.shape[1] > 50 else r                       # float32 for wide tables: the US table took 1.6 GB before
    e = {h: r.pow(2).ewm(halflife=h, min_periods=60, ignore_na=True).mean().astype(r.dtypes.iloc[0]) for h in (10, 30, 120, 500)}
    mid = (e[10] + e[30] + e[120]) / 3
    slow = (e[30] + e[120] + e[500]) / 3
    return {"fast": np.sqrt(e[10]), "mid": np.sqrt(mid), "slow": np.sqrt(slow), "floor": np.sqrt(np.maximum(mid, .6 * slow))}


def run(name, C, h, ok=None, step=1, first=None, last=2026, low_=None, fits=None):
    """C: closes (days x names). low_: lowest low of the next h sessions as a share of C (then the floor is 'never trades below')."""
    r = np.log(C / C.shift(1))
    V = vols(r)
    F = np.log(C.shift(-h) / C) if low_ is None else np.log(low_)
    if ok is not None:
        F = F.where(ok)
    yr = C.index.year.to_numpy()
    idx = np.arange(0, len(C), step)
    f = F.to_numpy("f4")[idx]
    m = np.isfinite(f)
    ii = np.repeat(idx, m.sum(1))
    f = f[m]
    s = {k: v.to_numpy("f4")[idx][m] * np.sqrt(h) for k, v in V.items()}
    good = np.ones(len(f), bool)
    for v in s.values():
        good &= np.isfinite(v) & (v > 1e-5)
    ii, f = ii[good], f[good]
    s = {k: v[good] for k, v in s.items()}
    yi = yr[ii]
    y0 = yi.min()
    first = first or y0 + 4
    rows = []
    for lev in LEVELS:
        for side in ("range", "floor") if low_ is None else ("touch",):
            out = []
            a = 1 - lev
            qs = (a / 2, 1 - a / 2) if side == "range" else (a, 1.)
            hist = {}
            for y in range(y0 + 2, last + 1):
                J = int(np.searchsorted(yr, y))
                te = yi == y
                if not te.any():
                    continue
                told = ii[te] + h < int(np.searchsorted(yr, y + 1))       # answers known by the next 1 January: only these judge a recipe
                cand = {}
                for k, sv in s.items():
                    for mem in ("all", "4y", "bad"):
                        past = ii + h < J
                        if mem == "4y":
                            past &= yi >= y - 4
                        if past.sum() < 200:
                            continue
                        z = f[past] / sv[past]
                        if mem == "bad":  # the third-worst of ten years instead of the average year
                            yy = yi[past]
                            Q = np.array([np.quantile(z[yy == u], qs) for u in np.unique(yy) if (yy == u).sum() >= 50])
                            if len(Q) < 3:
                                continue
                            lo, hi = np.quantile(Q[:, 0], .3), np.quantile(Q[:, 1], .7)
                        else:
                            lo, hi = np.quantile(z, qs)
                        x = f[te]
                        L = lo * sv[te]
                        U = hi * sv[te] if side == "range" else np.full(te.sum(), np.inf)
                        if side == "range":
                            sc = U - L + 2 / a * (np.maximum(L - x, 0) + np.maximum(x - U, 0))
                        else:
                            sc = -L + 1 / a * np.maximum(L - x, 0)
                        cand[k, mem] = (L, U, x, sc[told].mean() if told.any() else np.nan)
                if not cand:
                    continue
                known = {k: np.mean(hist[k]) for k in cand if len(hist.get(k, [])) >= 2}
                pick = min(known, key=known.get) if known else (("mid", "all") if ("mid", "all") in cand else next(iter(cand)))
                for k, v in cand.items():
                    hist.setdefault(k, []).append(v[3]) if np.isfinite(v[3]) else None
                if y < first:
                    continue
                L, U, x, _ = cand[pick]
                out.append(pd.DataFrame(dict(y=y, i=ii[te], hit=(x >= L) & (x <= U), L=L, U=U, x=x)))
            if fits is not None:                       # the recipe and the two distances for the year to come
                known = {k: np.mean(v) for k, v in hist.items() if len(v) >= 2}
                k, mem = min(known, key=known.get)
                z = f / s[k]
                if mem == "4y":
                    z = z[yi >= last - 3]
                if mem == "bad":
                    Q = np.array([np.quantile(z[yi == u], qs) for u in np.unique(yi) if (yi == u).sum() >= 50])
                    lo, hi = np.quantile(Q[:, 0], .3), np.quantile(Q[:, 1], .7)
                else:
                    lo, hi = np.quantile(z, qs)
                fits[f"{name}|{h}|{side}|{int(100 * lev)}"] = [k, round(float(lo), 4), round(float(hi), 4)]
            g = pd.concat(out)
            low1, B = low(g.hit, g.i // h)
            yb = g.groupby("y").hit.mean()
            miss = g[~g.hit & (g.x < g.L)]
            rows.append(dict(group=name, h=h, side=side, stated=int(100 * lev), got=100 * g.hit.mean(), low=100 * low1, blocks=B, worst_year=f"{yb.idxmin()}:{100 * yb.min():.0f}", yrs_ok=f"{int((yb >= lev - .02).sum())}/{len(yb)}",
                         floor=100 * np.expm1(g.L.median()), top=100 * np.expm1(g.U.median()) if side == "range" else np.nan, when_wrong=100 * np.expm1(miss.x).mean() if len(miss) else np.nan, last="/".join(pick)))
    return rows


if __name__ == "__main__":
    import json
    from functools import partial

    which, R, FT = sys.argv[1], [], {}
    run = partial(run, fits=FT)
    if which == "markets":
        px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet")
        px.index = pd.to_datetime(px.index)
        print(list(px.columns))
        for c, a in (("^GSPC", "1960"), ("^IXIC", "1975"), ("^JKSE", "1996"), ("GC=F", "2001"), ("CL=F", "2001")):
            s = px[c].dropna().loc[a:]
            s = s[s > 0].to_frame()
            for h in (1, 5, 20, 60):
                R += run(c, s, h)
    if which == "coins":
        z = {k: pd.read_parquet(RS / f"round22/picks_coins/data/daily_{k}.parquet") for k in ("close", "qv", "low")}
        cols = [c for c in z["close"].columns if c.startswith("binance:")]
        for k in z:
            z[k] = z[k].reindex(columns=cols)
            z[k].index = z[k].index.tz_localize(None)
        C = z["close"]
        ok = z["qv"].rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 100
        for h in (1, 7, 30):
            lw = z["low"][::-1].rolling(h, min_periods=h).min()[::-1].shift(-1) / C
            for nm, c in (("BTC", ["binance:BTCUSDT"]), ("ETH", ["binance:ETHUSDT"])):
                R += run(nm, C[c], h, first=2022) + run(nm, C[c], h, first=2022, low_=lw[c])
            R += run("top 100 coins", C, h, ok=ok, step=1 if h == 1 else 3, first=2022) + run("top 100 coins", C, h, ok=ok, step=1 if h == 1 else 3, first=2022, low_=lw)
    if which == "idx":
        d = pd.to_datetime(np.load(IDXD / "days.npy"))
        a = {k: pd.DataFrame(np.load(IDXD / f"{k}.npy").T, index=d).loc["2008":] for k in "CLRV"}
        ok = ((a["R"] * a["V"]).rolling(20, min_periods=15).mean() >= 1e9) & a["C"].notna()
        print("liquid names by year", ok.sum(axis=1).groupby(ok.index.year).median().astype(int).to_dict())
        C = a["C"].ffill(limit=60)
        for h in (1, 5, 20, 60):
            lw = a["L"][::-1].rolling(h, min_periods=1).min()[::-1].shift(-1) / C
            R += run("IDX liquid stocks", C, h, ok=ok, step=3, first=2013) + run("IDX liquid stocks", C, h, ok=ok, step=3, first=2013, low_=lw)
    if which == "us":
        U = RS / "round19/us_factory/data"
        days = pd.to_datetime(np.load(U / "meta.npz", allow_pickle=True)["days"])
        MC, P = (np.load(U / f"{f}.npy", mmap_mode="r") for f in ("MC", "Pf"))
        cols = np.flatnonzero(np.asarray(MC[::20] >= 1e10).any(0))
        ok = pd.DataFrame(np.asarray(MC[:, cols]), index=days).rank(axis=1, ascending=False) <= 500
        C = pd.DataFrame(np.asarray(P[:, cols]), index=days)
        C = C.where(C > 0)
        print(C.shape, days[0], days[-1])
        for h in (1, 5, 20, 60):
            R += run("US 500 largest", C, h, ok=ok, step=5, first=2014)
    R = pd.DataFrame(R)
    R.to_csv(DATA / f"s1_{which}.csv", index=False)
    (DATA / f"s1_{which}_fit.json").write_text(json.dumps(FT), encoding="utf-8")
    print(R[R.side != "range"].drop(columns=["top"]).to_string(index=False, float_format=lambda v: f"{v:.1f}"))
