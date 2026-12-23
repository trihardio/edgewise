"""Prize-end fade: short a coin's perp at the hour its Binance trading prize (tournament, trading competition) ends, long BTC and ETH against it. The end hour stands in the notice, days ahead.
Same engine, costs and yearly rolling choice as upfade.py. Control: the same coin at the START of the same prize, and other hours."""
import sys; from upfade import *
KP = dict(tournament=r"tournament|competition|traders league|trade .*(share|win)|trading challenge", creator=r"creatorpad|on creator|binance square", quiz=r"learn|quiz", voucher=r"voucher prize pool|grab a share")
def promos():
    u = pd.read_csv(D / "notice/promo.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)); r = []; got = 0
    for x in u.itertuples():
        b = body(x.code)
        if not b: continue
        got += 1; rel = pd.Timestamp(x.ms, unit="ms", tz="UTC"); low = x.title.lower(); kd = next((k for k, p in KP.items() if re.search(p, low)), "other"); ds = []
        for m in re.finditer(r"(20\d\d)[-/](\d\d)[-/](\d\d)(?:\D{1,4}(\d{1,2}):(\d\d)( ?[AP]M)?)?", b.split("|", 1)[-1]):
            try: ds.append(pd.Timestamp(f"{m[1]}-{m[2]}-{m[3]}", tz="UTC") + pd.Timedelta(hours=(int(m[4]) % 12 + 12 if m[6] and "P" in m[6] else int(m[4])) if m[4] else 0, minutes=int(m[5] or 0)))
            except Exception: pass
        if not ds: continue
        st = ds[0] if abs(ds[0] - rel) < pd.Timedelta(days=12) else rel; en = [d for d in ds[1:4] if pd.Timedelta(hours=20) < d - st < pd.Timedelta(days=100) and d - rel > pd.Timedelta(hours=12)]
        if not en: continue
        for c in coins(x.title):
            if c in ("BTC", "ETH", "BNB", "SOL", "XRP", "DOGE"): continue
            for w, t in (("start", st), ("end", en[0])):
                h = int(np.ceil((t - T0).total_seconds() / 3600)); i = base[c]
                if h < 300 or h + 13 > NH: continue
                o, f, v = arr(i)
                if not np.isfinite(o[[h, h - 24]]).all(): continue
                a72 = o[h - 72] if np.isfinite(o[h - 72]) else o[h - 24]; r.append(dict(c=c, i=i, h=h, d=t, w=w, rel=rel, kind=kd, days=(en[0] - st).total_seconds() / 86400, dv=24 * np.nanmean(v[max(0, h - 73):h - 1]), ru72=np.log(o[h] / a72) - M[h] + M[h - 72], age=int(np.isfinite(o[:h]).sum()), title=x.title[:80]))
    e = pd.DataFrame(r).sort_values(["w", "i", "h", "rel"]).drop_duplicates(["w", "i", "h"]); print(len(u), "notices,", got, "texts"); return e.sort_values("h").reset_index(drop=True)
FL2 = dict(all=lambda e: e.ru72 > -9, tournament=lambda e: e.kind == "tournament", up=lambda e: (e.kind == "tournament") & (e.ru72 > 0), liquid=lambda e: (e.kind == "tournament") & (e.dv > 1e7), old=lambda e: (e.kind == "tournament") & (e.age > 90 * 24)); HS2 = (24, 48, 96, 168); cfg2 = list(itertools.product(FL2, HS2, (True, False)))
def xs(g, H):   # plain move against the average coin
    o = []
    for i, h in zip(g.i, g.h): p = pd.Series(arr(int(i))[0][h:min(h + H, NH - 1) + 1]).ffill().values; o.append(np.log(p[-1] / p[0]) - M[min(h + H, NH - 1)] + M[h])
    return np.array(o)
if __name__ == "__main__":
    z = promos(); z = z[z.dv > 1e6].reset_index(drop=True); z.to_parquet(D / "endfade_ev.parquet"); print("rows", z.groupby(["w", "kind"]).size().to_dict(), "median days", z.days.median().round(1))
    for w in ("start", "end"):
        g = z[(z.w == w) & (z.kind == "tournament")]
        for lab, q in [("all", g)] + [(str(y), g[g.d.dt.year == y]) for y in range(2020, 2027)] + [("young < 90 d", g[g.age < 2160]), ("old", g[g.age >= 2160]), ("not alpha", g[~g.title.str.contains("Alpha|Trading Competition: Trade")])]:
            if len(q) > 4: t = " ".join(f"{H}h {100*(x := xs(q, H)).mean():+.1f}({(k := pd.Series(x).groupby(q.h.values // 24).mean()).mean()/k.std()*len(k)**.5:+.1f})" for H in HS2); print(f"{w:5s} {lab:13s} n {len(q):3d} against the average coin: {t} med96 {100*np.median(xs(q, 96)):+.1f}")
    e = z[z.w == "end"].reset_index(drop=True); y = e.d.dt.year; q = e[e.kind == "tournament"].reset_index(drop=True)
    for H in HS2: t = np.array([g.sum() for _, g in legs(q, H, True)]); d_ = pd.Series(t).groupby(q.h.values // 24).mean(); print(f"tournament ends, hedged, {H:3d} h net a trade {100*t.mean():+.2f}% (t {d_.mean()/d_.std()*len(d_)**.5:+.1f}) win {100*(t>0).mean():.0f}%", {int(k): round(100 * t[q.d.dt.year == k].mean(), 1) for k in sorted(q.d.dt.year.unique())})
    A = np.array([toD(book(legs(e[FL2[c[0]](e)], c[1], c[2]))) for c in cfg2]); a0 = np.flatnonzero(YR == 2020)[0] + 150
    def roll(A, K, y0=2022):
        out = np.zeros(A.shape[1]); pk = {}
        for k in range(y0, 2027): t = (YR < k) & (np.arange(len(YR)) >= a0); s = A[:, t].mean(1) / (A[:, t].std(1) + 1e-9); b = np.argsort(-s)[:K]; out[YR == k] = A[b][:, YR == k].mean(0); pk[k] = [cfg2[i] for i in b[:3]]
        return out[YR >= y0], pk
    y2 = YR[YR >= 2022]; print(len(cfg2), "versions, positive", (A[:, a0:].mean(1) > 0).mean().round(2))
    for K in (1, 5, 10, 40): r, pk = roll(A, K); print(f"ROLLING top {K:2d}", st(r), yrs(r, y2))
    r, pk = roll(A, 5); print("picks", pk); pd.DataFrame(dict(date=day[YR >= 2022].strftime("%Y-%m-%d"), ret=r)).to_csv(Path(__file__).parent / "returns_prize_end_fade.csv", index=False)
    import upfade as U; C2 = U.COST.copy()
    for nm, kw in (("costs x2", {}), ("1 h late", dict(late=1)), ("6 h late", dict(late=6)), ("stop 20%", dict(stop=.2))):
        if nm == "costs x2": U.COST = C2 * 2; U.HC = .0014
        B_ = np.array([toD(book(legs(e[FL2[c[0]](e)], c[1], c[2], **kw))) for c in cfg2]); U.COST, U.HC = C2, .0007; r1, _ = roll(B_, 5); print(f"  {nm:10s}", st(r1), yrs(r1, y2))
