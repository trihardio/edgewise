"""Notice miner: for each of 24 kinds of Binance notice, long or short the named coin from the next full hour, 96 to 336 hours, hedged. Every January keep the settings that worked before."""
from fades import *
e = pd.read_parquet(D / "notice_ev.parquet"); e["h"] = np.ceil((e.ms / 1000 - T0.timestamp()) / 3600 + 1 / 60).astype(int); e = e[(e.h > 300) & (e.h < NH - 20)]; keep = []
for i, h in zip(e.i, e.h): o, _, v = arr(int(i)); keep.append(np.isfinite(o[[h, h - 24]]).all() and 24 * np.nanmean(v[h - 25:h - 1]) > 1e6)
e = e[keep].sort_values(["tag", "i", "h"]); e = e[~((e.tag == e.tag.shift()) & (e.i == e.i.shift()) & (e.h - e.h.shift() < 96))]; tags = [t for t, n in e.tag.value_counts().items() if n >= 40]; G = []; A = []
for t in tags:
    q = e[e.tag == t]
    for H in (96, 168, 336):
        for hg in ("majors", "alts"):
            MULT[0] = 0.; L = trades(q, H, hg); MULT[0] = 1.; cc = [2 * COST[int(i)] + .0014 * (1 if hg == "majors" else 1.7) for i in q.i.values][:len(L)]
            for sd in (1, -1):
                Z = []
                for (h, g, v), c in zip(L, cc): g = sd * g; g = g.copy(); g[0] -= c / 2; g[-1] -= c / 2; Z.append((h, g, v))
                A.append(toD(bk(Z, "vol", .2))); G.append((t, H, hg, "short" if sd > 0 else "long"))
A = np.array(A); a0 = np.flatnonzero(YR == 2020)[0] + 90; y2 = YR[YR >= 2022]; print(len(e), "events", len(tags), "kinds", len(G), "versions")
for K in (3, 10, 20): r, pk = roll(A, K, 2022, a0, G); print(f"ROLLING top {K}", st(r), yrs(r, y2)); 
print("picks", {k: [x for x in v] for k, v in pk.items()}); s = A[:, a0:].mean(1) / A[:, a0:].std(1) * 365 ** .5; o = np.argsort(-s)[:10]; print("best in hindsight", [(G[i], round(float(s[i]), 2)) for i in o])
