"""Upgrade fade: short a coin's perp from the hour of its announced network upgrade or hard fork (Binance notice, release time and upgrade time from the text), long BTC and ETH against it.
Hourly Binance/Bybit perp opens, real funding, 0.05% fee plus slippage a side (coins.csv: 0.02% majors, 0.10% others, 1% memes). Each January the settings are chosen on earlier years only."""
from notice_ev import *; import itertools
T0 = pd.Timestamp("2019-12-01", tz="UTC"); OP, FU, QV = (np.load(S / f"{k}.npy", mmap_mode="r") for k in ("open", "fund", "qv")); N0 = OP.shape[1]
dec = pd.read_parquet(S.parents[2] / "round19/ml_crypto/data/dec_h.parquet"); df_ = pd.read_parquet(S.parents[2] / "round19/ml_crypto/data/dec_f.parquet"); print("december funding table", df_.shape, df_.index.names, list(df_.columns)[:4]); DS = {s: g.droplevel(0) for s, g in dec.groupby(level=0)}; dix = pd.date_range("2026-12-01", periods=504, freq="h", tz="UTC"); NH = N0 + 504; cache = {}
def arr(i):
    """open, funding, dollar volume of coin i, December 2026 joined on"""
    if i not in cache:
        s = C.symbol[i]; g = DS[s].reindex(dix) if s in DS and C.exchange[i] == "binance" else None; z = np.full(504, np.nan); f = lambda k: z if g is None or k not in g else g[k].to_numpy(float)
        cache[i] = tuple(np.r_[np.asarray(a[i], np.float64), f(k)] for a, k in ((OP, "open"), (FU, "fund"), (QV, "qv")))
    return cache[i]
def market():
    m = np.load(D / "mkt.npy"); r = np.zeros(504); n = np.zeros(504)
    for s, g in DS.items(): x = np.diff(np.log(g.open.reindex(dix).to_numpy(float)), append=np.nan); ok = np.isfinite(x); r[ok] += np.clip(x[ok], -.3, .3); n[ok] += 1
    d = r / np.maximum(n, 1); return np.r_[m, m[-1] + np.r_[0, np.cumsum(d)[:-1]]]
def dates(b, rel):
    b2, ds = b.split("|", 1)[-1], []
    for m in re.finditer(r"(20\d\d)[-/](\d\d)[-/](\d\d)(?:[^\d]{1,4}(\d{1,2}):(\d\d)( ?[AP]M)?)?", b2):
        try: d = pd.Timestamp(f"{m[1]}-{m[2]}-{m[3]}", tz="UTC") + pd.Timedelta(hours=(int(m[4]) % 12 + 12 if m[6] and "P" in m[6] else int(m[4])) if m[4] else 12, minutes=int(m[5] or 0))
        except Exception: continue
        if pd.Timedelta(hours=2) < d - rel < pd.Timedelta(days=45) and all(abs(d - z) > pd.Timedelta(hours=6) for z in ds) and not re.search(r"suspend|resum|deposit", b2[max(0, m.start() - 40):m.start()], re.I): ds.append(d)
    return ds
def events():
    u = pd.read_csv(D / "notice/upw.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)); r = []
    for x in u.itertuples():
        b = body(x.code); cs = sorted(coins(x.title), key=lambda c: x.title.find(c)); rel = pd.Timestamp(x.ms, unit="ms", tz="UTC"); ds = dates(b, rel) if b else []
        for n, c in enumerate(cs):
            if not ds: continue
            d = ds[n] if len(ds) == len(cs) else ds[0]; h = int(np.ceil((d - T0).total_seconds() / 3600)); i = base[c]
            if h < 300 or h + 13 > NH: continue
            o, f, v = arr(i)
            if not np.isfinite(o[[h, h - 72, h - 24]]).all(): continue
            r.append(dict(c=c, i=i, h=h, d=d, rel=rel, lead=(d - rel).total_seconds() / 3600, dv=24 * np.nanmean(v[h - 169:h - 1]), ru24=np.log(o[h] / o[h - 24]) - M[h] + M[h - 24], ru72=np.log(o[h] / o[h - 72]) - M[h] + M[h - 72], vr=np.log((np.nansum(v[h - 25:h - 1]) + 1) / (np.nansum(v[h - 193:h - 25]) / 7 + 1)), title=x.title[:70]))
    e = pd.DataFrame(r).sort_values(["i", "h", "rel"]).drop_duplicates(["i", "h"]); e = e[~((e.i == e.i.shift()) & (e.h - e.h.shift() < 48))]; return e.sort_values("h").reset_index(drop=True)
M = market(); BTC, ETH = arr(base["BTC"]), arr(base["ETH"]); COST = (C.fee + C.slip).values; HC = .0007
def legs(e, H, hedge, stop=None, late=0):
    """hourly return path of each trade per $1 short: list of (h0, path) after all costs"""
    out = []
    for i, h in zip(e.i, e.h):
        o, f, _ = arr(int(i)); h = h + late; z = min(h + H, NH - 1); p = o[h:z + 1]; p = pd.Series(p).ffill().values
        if len(p) < 2 or not np.isfinite(p[0]): out.append((h, np.zeros(1))); continue
        g = -(np.diff(p) / p[0]) + np.nan_to_num(f[h:z]) * p[:-1] / p[0]; g[0] -= COST[int(i)]; g[-1] -= COST[int(i)] * p[-1] / p[0]
        if stop:
            k = np.flatnonzero(p[1:] / p[0] - 1 > stop)
            if len(k): k = k[0]; g = np.r_[g[:k + 1], np.zeros(len(g) - k - 1)]; g[k] -= COST[int(i)]
        if hedge:
            for q in (BTC, ETH): b = q[0][h:z + 1]; g = g + .5 * (np.diff(b) / b[0] - np.nan_to_num(q[1][h:z]) * b[:-1] / b[0]); 
            g[0] -= HC; g[-1] -= HC
        out.append((h, g))
    return out
def book(L, w=.25, cap=1.):
    x = np.zeros(NH); n = np.zeros(NH)
    for h, g in L: x[h:h + len(g)] += g; n[h:h + len(g)] += 1
    return x * np.minimum(w, cap / np.maximum(n, 1))      # weight w a trade, all together at most cap
day = pd.date_range(T0, periods=NH // 24, freq="D"); toD = lambda x: x[:NH // 24 * 24].reshape(-1, 24).sum(1); YR = day.year.values
def st(r): e = np.cumprod(1 + r); return f"{100*(e[-1]**(365/len(r))-1):6.1f}% sh {r.mean()/(r.std()+1e-12)*365**.5:5.2f} dd {100*(1-e/np.maximum.accumulate(e)).max():4.1f}"
yrs = lambda r, y: {int(k): round(float(100 * (np.prod(1 + r[y == k]) - 1)), 1) for k in np.unique(y)}
FL = dict(all=lambda e: e.ru72 > -9, up=lambda e: e.ru72 > 0, up3=lambda e: e.ru72 > .03, liquid=lambda e: e.dv > 1e7, notpump=lambda e: e.ru72 < .1); HS = (12, 24, 48, 96, 168); cfg = list(itertools.product(FL, HS, (True, False)))
if __name__ == "__main__":
    e = events(); e = e[e.dv > 1e6].reset_index(drop=True); e.to_parquet(D / "upfade_ev.parquet"); y = e.d.dt.year; print(len(e), "events", y.value_counts().sort_index().to_dict(), "coins", e.c.nunique(), "days", e.d.dt.floor("D").nunique(), "median $ a day", round(e.dv.median() / 1e6, 1), "M")
    for hg in (True, False):
        for H in HS: t = np.array([g.sum() for _, g in legs(e, H, hg)]); d_ = pd.Series(t).groupby(e.h.values // 24).mean(); print(f"hedge {hg!s:5s} {H:3d} h net a trade {100*t.mean():+.2f}% (t {d_.mean()/d_.std()*len(d_)**.5:+.1f}) win {100*(t>0).mean():.0f}% by year", {int(k): round(100 * t[y == k].mean(), 1) for k in sorted(y.unique())})
    X = {c: toD(book(legs(e[FL[c[0]](e)], c[1], c[2]))) for c in cfg}; A = np.array([X[c] for c in cfg]); a0 = np.flatnonzero(YR == 2021)[0]; print(len(cfg), "versions, positive since 2021", (A[:, a0:].mean(1) > 0).mean())
    def roll(A, K, y0=2022):
        out = np.zeros(A.shape[1]); pk = {}
        for k in range(y0, 2027): t = (YR < k) & (np.arange(len(YR)) >= a0 - 150); s = A[:, t].mean(1) / (A[:, t].std(1) + 1e-9); q = np.argsort(-s)[:K]; out[YR == k] = A[q][:, YR == k].mean(0); pk[k] = [cfg[i] for i in q[:3]]
        return out[YR >= y0], pk
    y2 = YR[YR >= 2022]
    for K in (1, 5, 10, 50): r, pk = roll(A, K); print(f"ROLLING top {K:2d}", st(r), yrs(r, y2)); 
    r, pk = roll(A, 5); print("picks", pk); pd.DataFrame(dict(date=day[YR >= 2022].strftime("%Y-%m-%d"), ret=r)).to_csv(Path(__file__).parent / "returns_upgrade_fade.csv", index=False)
    C2 = COST.copy()
    for nm in ("costs x2", "1 h late", "6 h late", "stop 20%", "half weight a trade (0.125)", "0.5 a trade"):
        if nm == "costs x2": COST = C2 * 2; HC = .0014
        B_ = np.array([toD(book(legs(e[FL[c[0]](e)], c[1], c[2], stop=.2 if "stop" in nm else None, late=dict([("1 h late", 1), ("6 h late", 6)]).get(nm, 0)), w={"half weight a trade (0.125)": .125, "0.5 a trade": .5}.get(nm, .25))) for c in cfg]); COST, HC = C2, .0007; r1, _ = roll(B_, 5); print(f"  {nm:28s}", st(r1), yrs(r1, y2))
    rng = np.random.default_rng(3); lk = []   # luck: same coins, same number of trades, any other hour within 60 days
    for _ in range(60):
        z = e.copy(); z["h"] = np.clip(z.h + rng.choice([-1, 1], len(z)) * rng.integers(240, 1440, len(z)), 300, NH - 200); keep = []
        for i, h in zip(z.i, z.h): o = arr(int(i))[0]; keep.append(np.isfinite(o[h]) and np.isfinite(o[h - 72])); z.loc[len(keep) - 1, "ru72"] = np.log(o[h] / o[h - 72]) - M[h] + M[h - 72] if keep[-1] else np.nan
        z = z[keep].sort_values("h").reset_index(drop=True); lk.append(np.prod(1 + roll(np.array([toD(book(legs(z[FL[c[0]](z)], c[1], c[2]))) for c in cfg]), 5)[0]) - 1)
    print("LUCK, other hours: total mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "best", round(100 * max(lk), 1), "real", round(100 * (np.prod(1 + r) - 1), 1))
