"""Scheduled hype on coins: network upgrades and hard forks whose date stands in the Binance title. Is there a sell-off from the upgrade date, bigger after a run-up (as with fan tokens)?"""
from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); op = np.load(S / "open.npy", mmap_mode="r"); NH = op.shape[1]; M = np.load(D / "mkt.npy"); r = []
t = T[T.title.str.contains(r"upgrade|hard fork|mainnet", case=False)]
for x in t.itertuples():
    m = re.findall(r"(20\d\d-\d\d-\d\d)", x.title); d = pd.Timestamp(m[-1], tz="UTC") if m else None
    if d is None or not pd.Timedelta(0) <= d + pd.Timedelta(hours=23) - pd.Timestamp(x.ms, unit="ms", tz="UTC") <= pd.Timedelta(days=40): continue
    for c in coins(x.title):
        h = int((d - T0).total_seconds() // 3600); p = np.log(np.asarray(op[base[c], max(0, h - 200):h + 200], np.float64)); mm = M[max(0, h - 200):h + 200]
        if h < 300 or len(p) < 400: continue
        q = p - mm; f = lambda a, b: q[200 + b] - q[200 + a]; r.append(dict(c=c, d=d, y=d.year, lead=(d - pd.Timestamp(x.ms, unit="ms", tz="UTC")).days, ru72=f(-72, 0), ru168=f(-168, 0), r12=f(0, 12), r24=f(0, 24), r48=f(0, 48), r96=f(0, 96), r168=f(0, 168)))
z = pd.DataFrame(r).dropna(subset=["r24", "ru72"]).drop_duplicates(["c", "d"]); print(len(z), "upgrades", z.groupby("y").size().to_dict())
def ln(g, n): a = g.groupby("d")[["ru168", "ru72", "r12", "r24", "r48", "r96", "r168"]].mean(); print(f"{n:22s} n {len(g):3d} " + " ".join(f"{k} {100*a[k].mean():+.1f}({a[k].mean()/a[k].std()*len(a)**.5:+.1f})" for k in a))
ln(z, "all"); ln(z[z.ru72 > .05], "run-up 72h > 5%"); ln(z[z.ru72 < -.05], "run-up < -5%"); ln(z[z.ru168 > .1], "run-up week > 10%"); ln(z[z.lead >= 5], "told 5+ days before")
