"""checks.py luck <v> : 150 random pickers with the same band, fills, slots and costs | hedge <v> : short IWM beside the chain, rolling choice of when | veto <v> : going-concern words and grown reports as a do-not-buy list"""
from final import *
W1, S1 = etf("IWM"), etf("SPY")
def luck(v, n=150):
    e, g = load(v); k = picks(e, g); y = yr[e["a"]]; pool = np.flatnonzero(np.isfinite(g) & (e["mc"] >= 5e7) & (e["mc"] < 3e8) & (e["hs"] < .015) & (e["px"] >= 2)); R = np.random.default_rng(1); o = []
    q = e["a"].astype(int) // 21; cnt = pd.Series(q[k]).value_counts(); by = {m: pool[q[pool] == m] for m in cnt.index}                       # as many names in every month as the rule buys
    for _ in range(n): r = R.random(len(g)); kk = np.concatenate([R.choice(by[m], min(c, len(by[m])), replace=False) for m, c in cnt.items()]); o.append(B.st(book(e, kk, r)[0], d0))
    c = np.array([x["cagr"] for x in o]); s = np.array([x["sh"] for x in o]); w = B.st(book(e, k, g)[0], d0); print(f"{v} simple form {w['cagr']:.1f}% sh {w['sh']:.2f} | {n} random pickers: mean {c.mean():.1f}% best {c.max():.1f}% sh mean {s.mean():.2f} best {s.max():.2f}", flush=True)
def hedge(v):
    v, tag = (v.split(":") + ["1x"])[:2]; z = np.load(DD / f"grid_{v}_{tag}.npz"); r, inv = z["r"].astype("f8"), z["inv"].astype("f8"); g = np.zeros(T); r0, i0, _ = roll(z["G"], 5, 2015); cw, cs = np.cumsum(np.log1p(W1)), np.cumsum(np.log1p(S1)); X = {"none": np.zeros(T)}
    for h in (.5, 1.):
        X[f"always {h}"] = np.full(T, h)
        for w in (21, 63, 126): d = np.r_[np.zeros(w), (cw - cs)[w:] - (cw - cs)[:-w]]; X[f"lag{w} {h}"] = h * (d < 0)
        m = pd.Series(np.exp(cw)); X[f"below200 {h}"] = h * (m < m.rolling(200).mean()).values
    O = []
    for n, x in X.items(): p = np.r_[0, (x * i0)[:-1]]; O.append(r0 - p * W1 - np.abs(np.diff(p, append=0)) * .0005 - p * .003 / 252); s = B.st(O[-1], d0); print(f"  {v} hedge {n:14s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} | " + " ".join(map(str, s["yr"].values())))
    O = np.array(O); c = np.zeros(T); nm_ = list(X); ch = {}; d15 = int(np.searchsorted(yr, 2015))
    for y in range(2016, 2027): a, b = np.searchsorted(yr, y), np.searchsorted(yr, y + 1); q = O[:, d15:a]; k = int(np.argmax(q.mean(1) / q.std(1))); c[a:b] = O[k, a:b]; ch[y] = nm_[k]
    line(f"{v} hedge chosen each January", c); print(ch); np.savez(DD / f"hedge_{v}_{tag}.npz", r=c)
def veto(v):
    import glob
    e, g = load(v); t = pd.read_parquet(DD / "times.parquet"); an = t.an.fillna("").str.replace("-", "").values; D_ = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DD / "fts/doubt_*.parquet"))]); S = set(D_.an.str.replace("-", "")); doubt = np.isin(an, list(S)); a, j = e["a"].astype(int), e["j"]; z = np.load(DD / f"ev_{v}.npz"); y21, y63 = np.clip(z["y21"], -1, 3), np.clip(z["y63"], -1, 3)
    s = np.lexsort((a, j)); pv = np.zeros(len(a), bool)
    for q in (1, 2, 3, 4): sh = np.r_[np.zeros(q, bool), doubt[s][:-q] & (j[s][q:] == j[s][:-q])]; pv[s] |= sh
    y0 = min(int(f[-12:-8]) for f in glob.glob(str(DD / "fts/doubt_*.parquet"))); b = (e["mc"] >= 5e7) & (e["mc"] < 3e8) & (e["px"] >= 2) & (e["hs"] < .015) & (yr[a] >= max(2016, y0 + 1)); f = lambda m: f"n {m.sum()} days {len(np.unique(a[m]))} y21 {np.nanmean(y21[m]) * 100:.2f} (t {np.nanmean(y21[m]) / np.nanstd(y21[m]) * m.sum() ** .5:.1f}) y63 {np.nanmean(y63[m]) * 100:.2f} (t {np.nanmean(y63[m]) / np.nanstd(y63[m]) * m.sum() ** .5:.1f})"
    print("years from", y0, "doubt in", doubt[b].mean().round(3)); print(" band: doubt, first in a year", f(b & doubt & ~pv)); print(" band: doubt, repeated", f(b & doubt & pv)); print(" band: no doubt", f(b & ~doubt)); lo = b & (g < .5); print(" low half of the score, doubt", f(lo & doubt), "| no doubt", f(lo & ~doubt))
    for y in range(max(2016, y0 + 1), 2027): m = b & doubt & (yr[a] == y); print("  ", y, m.sum(), f"y63 {np.nanmean(y63[m]) * 100:.1f} v rest {np.nanmean(y63[b & ~doubt & (yr[a] == y)]) * 100:.1f}", end=";")
    print(); d = pd.read_parquet(ME.parent / "us_text/data/docs.parquet"); d["an"] = d.an.astype(str).str.replace("-", ""); d = d.drop_duplicates("an").set_index("an"); db = d.db.reindex(an).values; dn = d.new_it.reindex(an).values
    for n, m in (("report grew by over 25%", db > .22), ("shrank by over 20%", db < -.22), ("new item headings", dn > 0)): print(" band:", n, f(b & m)); print("   picks > 0.97 with it", f(b & m & (g > .97)))
    k = picks(e, g, .97); k = k[yr[a[k]] >= max(2016, y0 + 1)]; print(" picks > 0.97: doubt", f(np.isin(np.arange(len(a)), k) & doubt), "| none", f(np.isin(np.arange(len(a)), k) & ~doubt))
    k = picks(e, g); w = B.st(book(e, k, g)[0], d0); w2 = B.st(book(e, k[~doubt[k]], g)[0], d0); print(f" book {w['cagr']:.1f}% sh {w['sh']:.2f}, without doubted names {w2['cagr']:.1f}% sh {w2['sh']:.2f}, vetoed {doubt[k].sum()} of {len(k)}")
    R = np.random.default_rng(2); o = [B.st(book(e, np.delete(k, R.choice(len(k), int(doubt[k].sum()), replace=False)), g)[0], d0)["sh"] for _ in range(40)]; print(" random vetoes of the same size: sharpe", np.mean(o).round(2), "best", max(o).round(2))
if __name__ == "__main__":
    for v in sys.argv[2:]: {"luck": luck, "hedge": hedge, "veto": veto}[sys.argv[1]](v)
