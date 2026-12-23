"""Grid of filing-day books -> data/grid.npz, then the rolling choice: each January the best five versions by Sharpe (or growth) on the years before trade the next year. Costs use the charged spread (hsc)."""
import evbook as B; from evbook import *
import time
e2 = np.load(D / "evt2.npz"); hsc = e2["hsc"]; B.hs = hsc
def rr(*v): return rel(np.where(np.isfinite(np.stack(v)).all(0), np.nansum(np.stack(v), 0), np.nan))
def scores():
    z = {h: np.load(D / f"evm2_{h}.npz") for h in (10, 21, 42)}; g = lambda h, k: [z[h][f"{f}_{k}"] for f in ("all", "acct")]; o = {}
    for h in (10, 21, 42): o[f"gbm{h}"] = rr(*g(h, "gbm")); o[f"ridge{h}"] = rr(*g(h, "ridge"))
    o["both21"] = rr(*g(21, "gbm"), *g(21, "ridge")); o["gbmall"] = rr(*[x for h in (10, 21, 42) for x in g(h, "gbm")]); o["grand"] = rr(*[x for h in (10, 21, 42) for k in ("gbm", "ridge") for x in g(h, k)]); return o
BANDS = {"50-300m": (5e7, 3e8), "50m-1b": (5e7, 1e9), "300m-2b": (3e8, 2e9)}
def picks(sc, bn, th, cap=.015, pmin=2): lo, hi = BANDS[bn]; return np.flatnonzero((sc > th) & (mc >= lo) & (mc < hi) & (hsc < cap) & (px >= pmin))
def roll(G, names, by="sh", top=5, y0=2016, first=2014):
    out = np.zeros(T); ch = {}
    for y in range(y0, 2027):
        p = (yr >= first) & (yr < y); m = G[:, p]; s = m.mean(1) / m.std(1) * 252 ** .5 if by == "sh" else np.log1p(m).sum(1); q = np.argsort(-s)[:top]; ch[y] = [names[i] for i in q]; t = yr == y; out[t] = G[q][:, t].mean(0)
    return out, ch
if __name__ == "__main__":
    t0 = time.time(); SC = scores(); np.savez(D / "scores.npz", **SC); G, nmz, info = [], [], []
    for sn, sc in SC.items():
        for bn in BANDS:
            for th in (.97, .98, .99):
                k = picks(sc, bn, th)
                for H in (10, 21, 42):
                    for n in (10, 20): r, inv, tr = book(k, sc, H, n, idle=tbill()); G.append(r.astype("f4")); nmz.append(f"{sn} {bn} >{th} H{H} n{n}"); s = st(r); info.append((nmz[-1], s["cagr"], s["sh"], s["dd"], len(tr), np.mean([x[3] for x in tr]) * 100, inv[yr >= 2014].mean()))
        print(sn, round(time.time() - t0), "s", flush=True)
    G = np.array(G); np.savez(D / "grid.npz", G=G, names=np.array(nmz)); pd.DataFrame(info, columns="name cagr sharpe dd trades avg invested".split()).round(3).to_csv(D / "grid_info.csv", index=False)
    t = pd.DataFrame(info, columns="name cagr sharpe dd trades avg inv".split()); print(len(t), "versions, positive", (t.cagr > 0).sum(), "cagr quantiles", t.cagr.quantile([.05, .25, .5, .75, .95]).round(1).tolist()); t["sc"] = t.name.str.split().str[0]; print(t.groupby("sc")[["cagr", "sharpe", "dd", "avg"]].median().round(2).to_string())
    for by in ("sh", "gr"):
        for top in (1, 5, 20): r, ch = roll(G, nmz, by, top); d0 = int(np.searchsorted(yr, 2016)); pr(f"ROLL {by} top{top}", r, r * 0, [], d0); print("   ", {y: v[0] for y, v in ch.items() if y in (2016, 2019, 2022, 2026)})
