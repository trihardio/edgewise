"""Shared Coin Account on 2025-10-10 with every coin at its worst price of the day at once, and its netted gross over time. Event books' exits sit at the wrong hour in the lab's lists and leave dust: gross is a little too high."""
import sys; from pathlib import Path
A = Path(__file__).resolve().parent.parent / "one_account"; sys.path.insert(0, str(A)); sys.argv = sys.argv[:1]
from engine import *
RT = pd.DataFrame({b: ret(b) for b in PERP}); L = RT.notna().astype(float); L = L.div(L.sum(axis=1), axis=0); NP, G = np.zeros((T, N), np.float32), np.zeros(T)
for b in PERP: H = positions(trades(b)[0]).astype(np.float32) * np.repeat(L[b].to_numpy(np.float32), 6)[:, None]; NP += H; G += np.abs(H).sum(1); del H
g = np.abs(NP).sum(1); y = np.asarray(IX.year); print("added up mean %.2f | netted mean %.2f, 99%% %.2f, max %.2f" % (G.mean(), g.mean(), np.percentile(g, 99), g.max()), "| by year", {k: (round(float(g[y == k].mean()), 2), round(float(g[y == k].max()), 2)) for k in range(2022, 2027)})
S = [str(s) for s in np.load(A / "data/g4.npz")["syms"]]; r17 = A.parent.parent / "round17/data"; o, h, l = (pd.read_parquet(r17 / f"{k}.parquet") for k in ("open", "high", "low")); t = pd.Timestamp("2025-10-10", tz=o.index.tz); o, h, l = (z.loc[t] for z in (o, h, l))
print("names", S[:3], list(o.index[:3])); f = lambda s: s.split(":")[-1].removesuffix(".P").removesuffix("-PERP"); key = {f(c): c for c in o.index if c.lower().startswith("binance")}
w = pd.Series(NP[list(IX.tz_localize(None) if IX.tz else IX).index(pd.Timestamp("2025-10-10 16:00"))], S); w = w[w.abs() > 1e-6]; k = [key.get(f(s)) for s in w.index]; ok = np.array([x is not None and np.isfinite(o[x]) for x in k]); a = [x for x, q in zip(k, ok) if q]; v = w[ok].to_numpy()
up, dn = (h[a] / o[a] - 1).to_numpy(float), (l[a] / o[a] - 1).to_numpy(float); print(f"10 October 2025 16:00: gross {w.abs().sum():.2f}, priced {np.abs(v).sum():.2f}, net {w.sum():.2f}, worst-price loss {100*(np.where(v > 0, v * dn, 0).sum() - np.where(v < 0, -v * up, 0).sum()):.1f}% of the account")
