"""First-of-month liquidations with true sides, 2020 to 2026, on the big venues: do coins go on moving against the side that was forced out?
Formation = all of day 1 (UTC), book from the open of day 2 (or day 3), held 7, 14 or 27 days. One independent book a month."""
from base import *
P = Pan("2020-01-01"); names = {}
for c, s in zip(P.coin, P.cols): names.setdefault(c, s)
def coin(ex, s):
    s = s.upper()
    for q in ("-USDT-SWAP", "-USD-SWAP", "-USDT", "USDT", "USD", "PERP"):
        if s.endswith(q): s = s[: -len(q)]; break
    for p in ("1000000", "10000", "1000"):
        if s.startswith(p): s = s[len(p):]
    return s
fr = []
for f in sorted((D / "td").glob("*.csv.gz")):
    if f.stat().st_size < 60: continue
    ex, m = f.name[:-7].rsplit("_", 1); x = pd.read_csv(f, usecols=["symbol", "side", "price", "amount"])
    if not len(x): continue
    x["c"] = [coin(ex, s) for s in x.symbol]
    x["u"] = x.price * x.amount                 # OKX counts contracts, so only its shares and counts mean something
    g = x.groupby(["c", "side"]).agg(u=("u", "sum"), n=("u", "size")).unstack(fill_value=0); fr.append(pd.DataFrame(dict(ex=ex, day=pd.Timestamp(m + "-01"), c=g.index, l=g["u"].get("sell", 0), s=g["u"].get("buy", 0), nl=g["n"].get("sell", 0), ns=g["n"].get("buy", 0))).reset_index(drop=True))
x = pd.concat(fr); x.to_parquet(D / "td.parquet")
print(x.groupby(["ex", x.day.dt.year]).c.nunique().unstack().fillna(0).astype(int).to_string())
U = P.uni(100); lc = np.log(P.c); vol30 = P.med1; rows = []
def run(sub, val, H, late=1, q=.2, resid=None):
    out = {}
    for day, g in sub.groupby("day"):
        t = P.idx.searchsorted(day) + late
        if t + H > len(P.idx) or P.idx[t - late] != day: continue
        g = g.set_index("c"); v = np.array([g[val].get(c, 0.) for c in P.coin], float); u = U[t] & ~np.isnan(P.o[t]); v = np.where(u, v, np.nan)
        if u.sum() < 30: continue
        if val == "net": v = v / vol30[t]
        if resid is not None: 
            R1 = pd.Series(np.where(u, resid[t], np.nan)).rank(pct=True) - .5; y = pd.Series(v).rank(pct=True) - .5; b = (y * R1).sum() / (R1 ** 2).sum(); v = (y - b * R1).to_numpy()
        r = pd.Series(-v).rank(pct=True, method="first").to_numpy(); L_, S_ = r > 1 - q, r <= q
        fw = np.nanprod(1 + np.nan_to_num(P.ret[t:t + H]), 0) - 1 - np.nansum(P.fp[t:t + H], 0); cost = 2 * P.side
        out[day] = (np.mean(fw[L_] - cost[L_]) - np.mean(fw[S_] + cost[S_])) / 2
    return pd.Series(out)
z = x[x.ex.isin(["binance-futures", "bybit", "huobi-dm-linear-swap"])].groupby(["day", "c"])[["l", "s", "nl", "ns"]].sum().reset_index()
def prep(d): return d.assign(net=d.l - d.s, share=(d.l - d.s) / (d.l + d.s), cnt=(d.nl - d.ns) / (d.nl + d.ns))
r1 = np.vstack([np.full((1, P.c.shape[1]), np.nan), (P.c / P.o - 1)[:-1]]); tr = []
for nm, d in [("Binance+Bybit+HTX", z)] + [(e, g) for e, g in x.groupby("ex")]:
    for val in ("net", "share", "cnt"):
        for H in (7, 14, 27):
            y = run(prep(d), val, H); y2 = run(prep(d), val, H, resid=r1); tr.append(["tardis_first_of_month", f"{nm}|{val}|{H}", round(y.mean() * 12 * 100, 1), round(y.mean() / y.std() * 12 ** .5, 2), "", "", f"{len(y)} months"])
            if val != "cnt": print(f"{nm:20s} {val:5s} {H:2d}d months {len(y)} mean {100*y.mean():5.2f}% t {y.mean()/y.std()*len(y)**.5:5.2f} | less day's return {100*y2.mean():5.2f}% t {y2.mean()/y2.std()*len(y2)**.5:5.2f} | before 2023-10 {100*y[:'2023-09'].mean():5.2f}% t {y[:'2023-09'].mean()/y[:'2023-09'].std()*len(y[:'2023-09'])**.5:5.2f}")
d = z.assign(net=0.); mom = run(d, "net", 14, resid=None)
base1 = {}
for H in (7, 14, 27):
    dd = pd.concat([pd.DataFrame(dict(day=q, c=P.coin, net=-r1[P.idx.searchsorted(q) + 1] * vol30[P.idx.searchsorted(q) + 1])) for q in sorted(z.day.unique()) if P.idx.searchsorted(q) + 1 < len(P.idx)]); y = run(dd.dropna().drop_duplicates(["day", "c"]), "net", H); print(f"the day's own return as the signal {H}d mean {100*y.mean():.2f}% t {y.mean()/y.std()*len(y)**.5:.2f}")
log(tr)
