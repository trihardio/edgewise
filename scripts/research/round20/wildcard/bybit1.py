"""Second venue, independent of Binance's notices: coin prizes on Bybit with their end time (official API). Move against the average coin from the end, from the start and at the same coin's age without a prize end."""
from upfade import *
from endfade import xs
b = pd.concat([pd.read_csv(D / "bybit" / f"{t}.tsv", sep="\t", header=None, names="ty rel st en tags title desc url".split(), quoting=3) for t in ("latest_activities", "new_crypto", "latest_bybit_news")]).dropna(subset=["title"]); r = []; OPT = r"splash|share|prize|competition|trade|win|reward|tournament|battle|campaign|carnival|earn"
b = b[b.title.str.contains(OPT, case=False)]; print(len(b), "titles")
for x in b.itertuples():
    if not (x.en > x.st + 2e7 and x.en - x.st < 100 * 864e5 and x.en > x.rel + 4e7): continue
    cs = [c for c in coins(x.title) if c not in ("BTC", "ETH", "BNB", "SOL", "XRP", "DOGE", "MNT", "SUN", "TON")]
    if len(cs) > 3: continue
    low = x.title.lower(); kd = "splash" if "splash" in low else "listing" if x.ty == "new_crypto" or "new listing" in low else "contest" if re.search("competition|trade|tournament|battle|share|prize", low) else "earn" if "earn" in low else "other"
    for c in cs:
        for w, t in (("start", x.st), ("end", x.en)):
            h = int(np.ceil((t / 1000 - T0.timestamp()) / 3600)); i = base[c]
            if h < 300 or h + 13 > NH: continue
            o, f, v = arr(i)
            if not np.isfinite(o[[h, h - 12]]).all(): continue
            a72 = o[h - 72] if np.isfinite(o[h - 72]) else o[h - 12]; r.append(dict(c=c, i=i, h=h, d=pd.Timestamp(t, unit="ms", tz="UTC"), w=w, kind=kd, dv=24 * np.nanmean(v[max(0, h - 73):h - 1]), ru72=np.log(o[h] / a72) - M[h] + M[h - 72], age=int(np.isfinite(o[:h]).sum()), title=x.title[:80]))
z = pd.DataFrame(r).drop_duplicates(["w", "i", "h"]); z = z[z.dv > 1e6].sort_values("h").reset_index(drop=True); z.to_parquet(D / "bybit_ev.parquet"); HH = (24, 48, 96, 168)
def show(g, n):
    if len(g) < 8: return
    t = " ".join(f"{H}h {100*(x := xs(g, H)).mean():+.1f}({(k := pd.Series(x).groupby(g.h.values // 24).mean()).mean()/k.std()*len(k)**.5:+.1f})" for H in HH); print(f"{n:22s} n {len(g):3d} d {g.h.floordiv(24).nunique():3d} {t} med96 {100*np.median(xs(g, 96)):+.1f}")
for w in ("start", "end"):
    g = z[z.w == w]; show(g, w.upper()); [show(q, f" {w} {k}") for k, q in g.groupby("kind")]; [show(q, f" {w} {y}") for y, q in g.groupby(g.d.dt.year)]; [show(g[(g.age >= a) & (g.age < b_)], f" {w} age {a//24}-{b_//24}d") for a, b_ in ((0, 480), (480, 1440), (1440, 4320), (4320, 10**6))]
rng = np.random.default_rng(5); E_ = z[z.w == "end"]; q = []      # control: other coins at the same age (within 10%), any date, 6 draws each
fst = {i: int(np.argmax(np.isfinite(arr(i)[0]))) for i in E_.i.unique()}
for x in E_.itertuples():
    for i in rng.choice(list(fst), 6):
        h = fst[i] + int(x.age * rng.uniform(.9, 1.1))
        if 300 < h < NH - 200 and np.isfinite(arr(int(i))[0][h]) and not ((E_.i == i) & ((E_.h - h).abs() < 240)).any(): q.append(dict(i=int(i), h=h, d=T0 + pd.Timedelta(hours=h), age=x.age))
q = pd.DataFrame(q); show(q, "CONTROL same age"); [show(q[(q.age >= a) & (q.age < b_)], f" control age {a//24}-{b_//24}d") for a, b_ in ((0, 480), (480, 1440), (1440, 4320), (4320, 10**6))]
