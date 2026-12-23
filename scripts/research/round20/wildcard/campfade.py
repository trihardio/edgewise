"""Prize fade: short a young coin's perp when a trading prize on it starts or ends (Binance notices, Bybit announcements), long BTC and ETH against it. Engine, costs and yearly rolling choice of upfade.py."""
import sys; from endfade import *; import upfade as U
def table():
    f = D / "camp_ev.parquet"
    if f.exists() and "new" not in sys.argv: return pd.read_parquet(f)
    a = promos(); a["ven"] = "binance"; b = pd.read_parquet(D / "bybit_ev.parquet"); b["ven"] = "bybit"; z = pd.concat([a, b], ignore_index=True)[["c", "i", "h", "d", "w", "ven", "kind", "dv", "ru72", "age", "title"]]
    z = z[(z.dv > 1e6)].sort_values(["w", "i", "h"]); z = z[~((z.i == z.i.shift()) & (z.w == z.w.shift()) & (z.h - z.h.shift() < 48))].sort_values("h").reset_index(drop=True); z.to_parquet(f); return z
FW = dict(end=("end",), start=("start",), both=("start", "end")); FA = dict(any=10**9, y180=180 * 24, y60=60 * 24); HC3 = (48, 96, 168); cfg3 = list(itertools.product(FW, FA, HC3, (True, False)))
pick = lambda z, c: z[z.w.isin(FW[c[0]]) & (z.age < FA[c[1]])]
def roll(A, K, y0=2023, a0=None, cfg=cfg3):
    a0 = np.flatnonzero(YR == 2020)[0] + 150 if a0 is None else a0; out = np.zeros(A.shape[1]); pk = {}
    for k in range(y0, 2027): t = (YR < k) & (np.arange(len(YR)) >= a0); s = A[:, t].mean(1) / (A[:, t].std(1) + 1e-9); b = np.argsort(-s)[:K]; out[YR == k] = A[b][:, YR == k].mean(0); pk[k] = [cfg[i] for i in b[:3]]
    return out[YR >= y0], pk
def grid(z, **kw): return np.array([toD(book(legs(pick(z, c), c[2], c[3], **{k: v for k, v in kw.items() if k != "w"}), w=kw.get("w", .15))) for c in cfg3])
if __name__ == "__main__":
    z = table(); print("events", len(z), z.groupby(["ven", "w"]).size().to_dict(), "by year", z.d.dt.year.value_counts().sort_index().to_dict(), "coins", z.c.nunique(), "days", z.h.floordiv(24).nunique(), "median $M a day", round(z.dv.median() / 1e6, 1))
    for w in ("start", "end"):
        for v in ("binance", "bybit"):
            for lo, hi in ((0, 60), (60, 180), (180, 9999)):
                g = z[(z.w == w) & (z.ven == v) & (z.age >= lo * 24) & (z.age < hi * 24)]
                if len(g) < 10: continue
                t = np.array([q.sum() for _, q in legs(g, 96, True)]); d_ = pd.Series(t).groupby(g.h.values // 24).mean(); yy = g.d.dt.year.values; print(f"{w:5s} {v:7s} age {lo}-{hi}d n {len(g):3d} hedged 96 h net {100*t.mean():+.2f}% (t {d_.mean()/d_.std()*len(d_)**.5:+.1f}) med {100*np.median(t):+.1f} win {100*(t>0).mean():.0f}%", {int(k): (round(100 * t[yy == k].mean(), 1), int((yy == k).sum())) for k in np.unique(yy)})
    A = grid(z); a0 = np.flatnonzero(YR == 2020)[0] + 150; y2 = YR[YR >= 2023]; print(len(cfg3), "versions, positive", (A[:, a0:].mean(1) > 0).mean().round(2))
    for K in (1, 5, 10, 54): r, pk = roll(A, K); print(f"ROLLING top {K:2d}", st(r), yrs(r, y2))
    r, pk = roll(A, 5); print("picks", pk); pd.DataFrame(dict(date=day[YR >= 2023].strftime("%Y-%m-%d"), ret=r)).to_csv(Path(__file__).parent / "returns_prize_fade.csv", index=False)
    C2 = U.COST.copy()
    for nm, kw in (("costs x2", {}), ("costs x3", {}), ("1 h late", dict(late=1)), ("6 h late", dict(late=6)), ("24 h late", dict(late=24)), ("stop 20%", dict(stop=.2)), ("stop 40%", dict(stop=.4)), ("0.3 a trade", dict(w=.3)), ("only Binance", {}), ("only Bybit", {}), ("without listings", {})):
        if "costs" in nm: U.COST = C2 * int(nm[-1]); U.HC = .0007 * int(nm[-1])
        q = z[z.ven == nm.split()[1].lower()] if "only" in nm else z[~z.kind.isin(["listing"]) & ~z.title.str.contains("New Listing|Introducing")] if "listings" in nm else z
        B_ = grid(q, **kw); U.COST, U.HC = C2, .0007; r1, _ = roll(B_, 5); print(f"  {nm:18s}", st(r1), yrs(r1, y2))
    fst = {i: int(np.argmax(np.isfinite(arr(i)[0]))) for i in z.i.unique()}; rng = np.random.default_rng(7); lk = []   # luck: another coin of the same age at another time, same count
    for _ in range(40):
        q = z.copy(); ii = rng.choice(list(fst), len(q)); hh = np.array([fst[i] for i in ii]) + (q.age.values * rng.uniform(.9, 1.1, len(q))).astype(int); ok = (hh > 300) & (hh < NH - 200); ok &= np.array([o and np.isfinite(arr(int(i))[0][h]) for i, h, o in zip(ii, hh, ok)]); q["i"], q["h"] = ii, hh; lk.append(np.prod(1 + roll(grid(q[ok].sort_values("h")), 5)[0]) - 1)
    print("LUCK, same-age coins at other times: mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "best", round(100 * max(lk), 1), "real", round(100 * (np.prod(1 + r) - 1), 1))
