"""Token swaps, migrations, rebrands and redenominations from four sources. First: broken jumps in the price store. Then the coin around the notice and around the day itself."""
from cc import *
BAD = {}
for i in range(NC):
    o = np.asarray(op[i], np.float64); k = np.flatnonzero(np.isfinite(o)); r = np.abs(np.diff(np.log(o[k]))); gap = np.diff(k); j = np.flatnonzero(r > 1.0)
    if len(j): BAD[i] = [(int(k[a + 1]), round(float(o[k[a + 1]] / o[k[a]]), 3), int(gap[a])) for a in j]
print("coins with a move over 2.7x between two printed hours:", len(BAD)); print("  ".join(f"{C.symbol[i]}:" + ",".join(f"{(T0 + pd.Timedelta(hours=h)):%y%m%d}x{m}g{g}" for h, m, g in v[:2]) for i, v in BAD.items())[:1500])
pd.Series({i: [h for h, _, _ in v] for i, v in BAD.items()}).to_json(D / "bad_jumps.json")
RX = r"token swap|contract swap|migrat|rebrand|redenominat|new ticker|ticker change|renam|token conversion|token split|token merge|token upgrade"; NO = r"wallet migrat|validator|node migrat|server|platform migrat|liquidity migrat|pool migrat|app migrat|testnet|nft|website"
z = pd.read_parquet(D / "cal.parquet"); z = z[z.title.str.contains(RX, case=False) & ~z.title.str.contains(NO, case=False)]; a = pd.DataFrame(dict(src="coindar", i=z.i, sym=z.sym, pub=z.ts, d0=z.d0, title=z.title))
print("coindar titles", a.title.value_counts().head(12).to_dict())
b = pd.read_parquet(D / "dated.parquet"); b = b[b.title.str.contains(RX, case=False)]; b = pd.DataFrame(dict(src="binance", i=b.i, sym=b.c, pub=b["pub"], d0=pd.to_datetime(b.eff, utc=True).dt.floor("D"), title=b.title))
o = pd.read_csv(D / "okx/all.tsv", sep="\t", header=None, names=["ty", "p", "bp", "title", "url"], quoting=3); o = o[o.title.astype(str).str.contains(RX, case=False)]; r = []
for x in o.itertuples():
    t = min(int(x.p), int(x.bp)) if int(x.p) < 1677900000000 else int(x.p)
    for w in set(re.findall(r"\b[A-Z0-9]{2,10}\b", x.title)) - {"OKX", "USDT", "USDC", "NFT", "API", "ETH", "BTC"}:
        if w in base: r.append(dict(src="okx", i=base[w], sym=w, pub=pd.Timestamp(t, unit="ms", tz="UTC"), d0=pd.NaT, title=x.title))
e = pd.concat([a, b, pd.DataFrame(r)]).sort_values("pub"); e["done"] = e.title.str.contains(r"complet|has been|concluded|finish", case=False); e.to_parquet(D / "swap_ev.parquet"); print(e.groupby(["src", "done"]).size().to_dict(), e.groupby(e["pub"].dt.year).size().to_dict())
def clean(q):
    """drop a trade window that holds a broken jump"""
    return q[[not any(h - 170 <= j <= h + 340 for j, _, _ in BAD.get(int(i), [])) for i, h in zip(q.i, q.h)]]
def first(q, gap=30 * 24):
    q = q.sort_values("h"); last, keep = {}, []
    for i, h in zip(q.i, q.h): keep.append(h - last.get(i, -10**9) >= gap); last[i] = h if keep[-1] else last.get(i)
    return q[keep]
e["h"] = np.ceil((e["pub"] - T0).dt.total_seconds() / 3600 + .02).astype(int); L = lambda q, t: line(q, t, (168, 24), (24, 72, 168))
print("--- from the notice"); n = e[~e.done]; L(clean(panel(first(n))), "first notice in 30 d, all"); [L(clean(panel(first(n[n.src == s]))), "  " + s) for s in ("coindar", "binance", "okx")]; L(clean(panel(first(e[e.done]))), "completed notices")
d = e.dropna(subset=["d0"]); d = d[d.d0 > d["pub"]]; d = d.assign(h=((pd.to_datetime(d.d0, utc=True) - T0).dt.total_seconds() / 3600).astype(int)); print("--- from 0:00 of the day"); q = clean(panel(first(d))); L(q, "all"); [L(clean(panel(first(d[d.src == s]))), "  " + s) for s in ("coindar", "binance")]
for y, g in q.groupby("y"): L(g, f"   {y}")
for nm, rx in (("rebrand", "rebrand|renam|ticker"), ("swap or migration", "swap|migrat|conver|merge"), ("redenomination", "redenom|split")): L(q[q.title.str.contains(rx, case=False)], "  " + nm)
for H in (72, 168, 336):
    for nm, s in (("notice", clean(panel(first(n)))), ("day", q)):
        T = [(h, g.sum()) for i, h in zip(s.i, s.h) if h + H < NH - 30 and (g := trade(int(i), int(h), H, -1)) is not None]; T = np.array(T); tline(T, f"short {H}h from the {nm}"); print("      median", round(100 * np.median(T[:, 1]), 2), "worst", np.sort(T[:, 1])[:3].round(2).tolist(), "best", np.sort(T[:, 1])[-3:].round(2).tolist(), "by year", {int(k): round(100 * float(v), 1) for k, v in pd.Series(T[:, 1]).groupby(YR[(T[:, 0] // 24).astype(int)]).mean().items()})
