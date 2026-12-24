"""How far is the panel's open from the first trade the exchange prints (FirstTrade in the daily summary: 15% of days to 2024, 93% from 2025), on the days each IDX book buys and sells, and what do the books make at that first trade?
Is the field itself right? It is held against Kaggle's first traded minute, November 2021 to January 2023. first.py <table>"""
import gzip, json
from voters import *
w = sys.argv[1]; s = D(w); T, N = s.T, s.N; pos = {n[:4]: j for j, n in enumerate(s.names)}; FT, OP = np.full((T, N), np.nan), np.full((T, N), np.nan)
for f in sorted((ME / "data/ss").glob("2*.gz")):
    i = s.days.get_indexer([pd.Timestamp(f.name[:8])])[0]
    if i < 0: continue
    for r in json.loads(gzip.decompress(f.read_bytes())).get("data") or []:
        j = pos.get(r["StockCode"].strip())
        if j is not None and r["Volume"]:
            if r["FirstTrade"]: FT[i, j] = r["FirstTrade"]
            if r["OpenPrice"]: OP[i, j] = r["OpenPrice"]
adj = np.asarray(s.a["C"], "float64") / np.asarray(s.g("R"), "float64"); FT *= adj; OP *= adj; O, L, H_, C, tk = (np.asarray(s.a[k] if k in s.a else s.g(k), "float64") for k in ("O", "L", "H", "C", "tk")); F = np.asarray(s.a["F"], "float64"); prev = np.vstack([np.full(N, np.nan), F[:-1]]); pool = np.array(s.g("pool")); out = np.isfinite(FT) & ((FT < L * .995) | (FT > H_ * 1.005)); print("first trades outside the day's range", int(out.sum()), "of", int(np.isfinite(FT).sum())); FT[out] = np.nan
BASE = RR.parents[1] / "data/cache/kaggle_ihsg/minutes"; e = []
for c in ("BBCA", "BBRI", "BMRI", "TLKM", "ASII", "ADRO", "ANTM", "BUMI", "MEDC", "INCO", "PTBA", "ITMG", "HRUM", "ELSA", "PGAS", "BRMS", "DOID", "ESSA", "AKRA", "UNTR"):
    if c not in pos or not (BASE / f"{c}.csv").exists(): continue
    x = pd.read_csv(BASE / f"{c}.csv", usecols=[0, 1, 4, 5], names=["t", "open", "close", "volume"], header=0); x = x[x.volume > 0]; g = x.groupby(pd.to_datetime(x.t.str[:10])); i = s.days.get_indexer(g.open.first().index); k = i >= 0; j = pos[c]; fm = g.open.first().to_numpy()[k] * C[i[k], j] / g.close.last().to_numpy()[k]
    for a, b, o, t in zip(fm, FT[i[k], j], O[i[k], j], tk[i[k], j]):
        if np.isfinite(b) and np.isfinite(o): e.append((abs(a - b) <= .51 * t, abs(a - o) <= .51 * t))
print(f"20 large names, days with a printed first trade: {len(e)}; it equals the first traded minute on {np.mean([x[0] for x in e]):.0%}, the panel's open does on {np.mean([x[1] for x in e]):.0%}")
a = s.at("2025-01-02"); ok = np.isfinite(FT) & np.isfinite(O) & pool; z = np.zeros((T, N), bool); z[a:] = True; print("share of liquid stock-days with a printed first trade, 2025 on", round(float(np.isfinite(FT)[a:][pool[a:]].mean()), 3), "| exchange open equals first trade", round(float((np.abs(OP / FT - 1) < 1e-6)[ok & z & np.isfinite(OP)].mean()), 3), "| panel open equals exchange open", round(float((np.abs(OP / O - 1) < 1e-3)[ok & z & np.isfinite(OP)].mean()), 3))
W = np.load(s.path / "W5i.npy").astype("float64"); Hh = np.load(s.path / ("W5h.npy" if (s.path / "W5h.npy").exists() else "W5.npy")).astype("float64"); smp = np.array(s.a["smp"]); sc = .75 * np.where(pool, s.g("net"), np.nan) + .25 * smp; rk = ranks(sc, np.isfinite(sc)); tp = order(sc, pool, 3); keep = s.a["O"]; on = np.ones(T, "uint8"); I = np.zeros((T, N))
for p in range(5): s.weekly(rk, tp, 3, 12, off=p, WI=I, on=on)
K = {"Vote Book as it runs": (Hh, dict(band=.01)), "Vote Book sooner, band 3%": (W, dict(band=.03)), "Neural Three, five days": (I / 5, dict(band=.02, cmax=1 / 3))}
g = lambda m: f"n {int(m.sum())}: first trade {100 * np.mean((FT / O - 1)[m]):+.2f}% from the panel's open (median {100 * np.median((FT / O - 1)[m]):+.2f}%, over one tick away {np.mean((np.abs(FT - O) > 1.01 * tk)[m]):.0%})"
print("2025-26, all liquid stock-days", g(ok & z))
for nm, (X, k) in K.items():
    q = s.account(X, H=True, **k); h = q["H"]; buy, sell = np.zeros((T, N), bool), np.zeros((T, N), bool); buy[1:] = (X[:-1] - h[:-1] > k["band"]) & (X[:-1] > 0); sell[1:] = (h[:-1] - X[:-1] > k["band"]) | ((h[:-1] > 0) & (X[:-1] <= 0)); print(nm); print("   buys ", g(ok & z & buy)); print("   sales", g(ok & z & sell)); o = []
    for P_ in (keep, np.where(np.isfinite(FT) & z, FT, keep)): s.a["O"] = arr(P_, "float32"); s.m.O = s.a["O"].ctypes.data; r = s.account(X, **k)["ret"]["2025":]; o.append(f"{100 * ((1 + r)['2025'].prod() - 1):.0f}% and {100 * ((1 + r)['2026'].prod() - 1):.0f}%, Sh {r.mean() / r.std() * 243 ** .5:.2f}")
    s.a["O"] = keep; s.m.O = keep.ctypes.data; print(f"   2025 and 2026 at the panel's open {o[0]}; at the first trade {o[1]}", flush=True)
