"""Coin promotions on Binance (trading tournaments, quizzes, CreatorPad, voucher pools): what the coin does from the notice, from the start and from the END of the prize period, against the average coin."""
import sys; from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); OP, QV = (np.load(S / f"{k}.npy", mmap_mode="r") for k in ("open", "qv")); NH = OP.shape[1]; M = np.load(D / "mkt.npy"); r = []
u = pd.read_csv(D / "notice/promo.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)); K = dict(tournament=r"tournament|competition|trade .*(share|win)|traders league", quiz=r"learn|quiz", creator=r"creatorpad|binance square|on creator", voucher=r"voucher prize pool|grab a share", earn=r"subscribe|locked|earn")
for x in u.itertuples():
    b = body(x.code); rel = pd.Timestamp(x.ms, unit="ms", tz="UTC"); low = x.title.lower(); kd = next((k for k, p in K.items() if re.search(p, low)), "other"); ds = []
    for m in re.finditer(r"(20\d\d)[-/](\d\d)[-/](\d\d)\D{1,4}(\d{1,2}):(\d\d)", b.split("|", 1)[-1]):
        try: ds.append(pd.Timestamp(f"{m[1]}-{m[2]}-{m[3]}", tz="UTC") + pd.Timedelta(hours=int(m[4]), minutes=int(m[5])))
        except Exception: pass
    st = ds[0] if ds and abs(ds[0] - rel) < pd.Timedelta(days=10) else rel; en = [d for d in ds[1:4] if pd.Timedelta(hours=20) < d - st < pd.Timedelta(days=100)]
    for c in coins(x.title):
        if c in ("BTC", "ETH", "BNB", "USDC"): continue
        for w, t in (("notice", rel), ("start", st), ("end", en[0] if en else None)):
            if t is None: continue
            h = int(np.ceil((t - T0).total_seconds() / 3600 + 1 / 60)); i = base[c]
            if h < 200 or h + 170 > NH: continue
            o = np.log(np.asarray(OP[i, h - 170:h + 170], np.float64)); q = o - M[h - 170:h + 170]
            if not np.isfinite(q[[170, 146]]).all(): continue
            q = pd.Series(q).ffill().values; r.append(dict(c=c, w=w, h=h, y=t.year, kind=kd, days=(en[0] - st).days if en else -1, pre72=q[170] - q[98], dv=24 * np.nanmean(QV[i, h - 25:h - 1]), **{f"r{k}": q[min(339, 170 + k)] - q[170] for k in (12, 24, 48, 96, 168)}))
z = pd.DataFrame(r).drop_duplicates(["c", "w", "h"]); z.to_parquet(D / "promo_ev.parquet"); print(len(u), "notices", sum(body(c) != "" for c in u.code), "texts,", len(z), "rows", z[z.w == "end"].y.value_counts().sort_index().to_dict(), "median length days", z.days[z.days > 0].median())
def ln(g, n):
    if len(g) < 12: return
    a = g.groupby(g.h // 24)[["pre72", "r12", "r24", "r48", "r96", "r168"]].mean(); print(f"{n:26s} n {len(g):3d} d {len(a):3d} " + " ".join(f"{k} {100*a[k].mean():+.1f}({a[k].mean()/a[k].std()*len(a)**.5:+.1f})" for k in a) + f" med96 {100*g.r96.median():+.1f}")
for w in ("notice", "start", "end"):
    g = z[z.w == w]; ln(g, w.upper()); [ln(q, f"  {w} {k}") for k, q in g.groupby("kind")]; [ln(q, f"  {w} {y}") for y, q in g.groupby("y")]; ln(g[g.pre72 > .05], f"  {w} after run-up"); ln(g[g.pre72 < 0], f"  {w} after fall")
