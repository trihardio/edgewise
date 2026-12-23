"""Coins around their network upgrade or hard fork (Binance notices since 2020, dates from the text): does a run-up into the date get sold? Same for matched dates without an event."""
from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); op = np.load(S / "open.npy", mmap_mode="r"); qv = np.load(S / "qv.npy", mmap_mode="r"); fu = np.load(S / "fund.npy", mmap_mode="r"); NH = op.shape[1]; M = np.load(D / "mkt.npy"); BT = np.log(np.asarray(op[base["BTC"]], np.float64)); r = []
u = pd.read_csv(D / "notice/upw.tsv", sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)); nt = 0
def feats(i, h):
    a = h - 200; x = np.log(np.asarray(op[i, a:h + 340], np.float64)); 
    if len(x) < 540 or not np.isfinite(x[[200, 128, 32]]).all(): return None
    q = x - M[a:h + 340]; f = lambda s, e: q[200 + e] - q[200 + s]; F = np.nancumsum(np.asarray(fu[i, a:h + 340], np.float64)); v = np.asarray(qv[i, a:h], np.float64); return dict(i=i, h=h, ru24=f(-24, 0), ru72=f(-72, 0), ru168=f(-168, 0), vr=np.log((np.nansum(v[-24:]) + 1) / (np.nansum(v[:-24]) / 176 * 24 + 1)), dv=np.nansum(v[-168:]) / 7, **{f"r{e}": f(0, e) for e in (12, 24, 48, 96, 168, 336)}, **{f"f{e}": F[200 + e] - F[200] for e in (48, 168)})
for x in u.itertuples():
    b = body(x.code); cs = sorted(coins(x.title), key=lambda c: x.title.find(c)); rel = pd.Timestamp(x.ms, unit="ms", tz="UTC"); ds = []
    if not b or not cs: continue
    b2 = b.split("|", 1)[-1]
    for m in re.finditer(r"(20\d\d)[-/](\d\d)[-/](\d\d)(?:[^\d]{1,4}(\d{1,2}):(\d\d)( ?[AP]M)?)?", b2):
        try: d = pd.Timestamp(f"{m[1]}-{m[2]}-{m[3]}", tz="UTC") + pd.Timedelta(hours=(int(m[4]) % 12 + 12 if m[6] and "P" in m[6] else int(m[4])) if m[4] else 12, minutes=int(m[5] or 0))
        except Exception: continue
        if pd.Timedelta(hours=2) < d - rel < pd.Timedelta(days=45) and all(abs(d - z) > pd.Timedelta(hours=6) for z in ds) and not re.search(r"suspend|resum|deposit", b2[max(0, m.start() - 40):m.start()], re.I): ds.append(d)
    if not ds: nt += 1; continue
    for n, c in enumerate(cs):
        d = ds[n] if len(ds) == len(cs) else ds[0]; h = int(np.ceil((d - T0).total_seconds() / 3600)); 
        if h < 300 or h + 340 >= NH: continue
        g = feats(base[c], h)
        if g: r.append(dict(c=c, d=d, lead=(d - rel).total_seconds() / 86400, **g))
z = pd.DataFrame(r).drop_duplicates(["c", "h"]).sort_values("h"); z["y"] = z.d.dt.year; z.to_parquet(D / "up_ev.parquet"); print(len(u), "notices,", nt, "without a usable date,", len(z), "events", z.y.value_counts().sort_index().to_dict(), "median lead days", z.lead.median().round(1))
R_ = [f"r{e}" for e in (12, 24, 48, 96, 168, 336)]
def ln(g, n):
    a = g.groupby(g.h // 24)[["ru72"] + R_ + ["f168"]].mean(); print(f"{n:26s} n {len(g):3d} " + " ".join(f"{k} {100*a[k].mean():+.1f}({a[k].mean()/a[k].std()*len(a)**.5:+.1f})" for k in a) + f" med168 {100*g.r168.median():+.1f}")
ln(z, "all"); [ln(g, f"year {y}") for y, g in z.groupby("y") if len(g) > 4]; [ln(z[(z.ru72 > a) & (z.ru72 <= b)], f"run-up {a} to {b}") for a, b in ((-1, -.05), (-.05, 0), (0, .03), (.03, .06), (.06, .1), (.1, 9))]; ln(z[z.ru168 > .1], "week run-up > 10%"); ln(z[z.vr > .5], "volume up"); hot = z[z.ru72 > .05]; [ln(g, f"  hot {y}") for y, g in hot.groupby("y")]
rng = np.random.default_rng(1); q = []   # control: the same coins with the same run-up on days without an upgrade
for i, g in z.groupby("i"):
    lo = np.log(np.asarray(op[i], np.float64)) - M; ru = np.full(NH, np.nan); ru[72:] = lo[72:] - lo[:-72]; ok = np.zeros(NH, bool); ok[300:NH - 340] = True
    for h in g.h: ok[max(0, h - 240):h + 240] = False
    for x in g.itertuples():
        c = np.flatnonzero(ok & (np.abs(ru - x.ru72) < .01)); 
        for h in rng.choice(c, min(8, len(c)), replace=False) if len(c) else []:
            k = feats(int(i), int(h)); 
            if k: q.append(dict(ref=x.ru72, y=x.y, **k))
q = pd.DataFrame(q); ln(q, "CONTROL all"); ln(q[q.ref > .05], "CONTROL run-up > 5%"); ln(q[q.ref > .1], "CONTROL run-up > 10%")
