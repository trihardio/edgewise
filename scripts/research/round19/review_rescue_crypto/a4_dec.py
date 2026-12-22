"""Append 1-22 Dec 2026 (raw Binance 4h klines saved by the lab, checked here against the panel on the overlap) and run the fixed rule on."""
import glob, os, json
from eng import *
D = load(); n = {s: j for j, s in enumerate(D["syms"])}; O, C4, QV, F, last = D["O"], D["C4"], D["QV"], D["F"], D["last"]
cut = int((pd.Timestamp("2026-12-01", tz="UTC") - T0) / pd.Timedelta(hours=1)); bad = []; miss = []; got = set()
for s, j in n.items():
    p = H.parent / f"rescue_crypto/data/dec/{s}.json"
    if last[j] < cut - 24: continue
    if not p.exists(): miss.append(s); continue
    a = np.array([[float(x) for x in (k[0], k[1], k[4], k[7])] for k in json.load(open(p))]); 
    if not len(a): miss.append(s); continue
    h = ((a[:, 0] / 3.6e6) - T0.value / 3.6e12).round().astype(int); m = h < cut
    i = h[m]; e = np.abs(a[m, 1] / O[i, j] - 1); bad.append(np.nanmax(e) if len(e) else 0)
    m = (h >= cut) & (a[:, 3] > 0)
    if not m.any(): continue
    got.add(s); O[h[m], j] = a[m, 1]; C4[h[m] // 4, j] = a[m, 2]; last[j] = h[m][-1]
    q = pd.Series(a[m, 3]).groupby(h[m] // 24).sum(); QV[q.index, j] = q
print("coins with December", len(got), "missing", len(miss), miss[:8], "worst open mismatch on overlap", max(bad), "last hour", T0 + pd.Timedelta(hours=int(last[D["b"]])))
f = pd.read_parquet(H.parent / "flowbook/data/dec_fund.parquet").reset_index(); f = f[f.t >= "2026-12-01"]; f["h"] = ((f.t - T0) / pd.Timedelta(hours=1)).round().astype(int); f = f[f.sym.isin(n)]
np.add.at(F, (f.h.to_numpy(), f.sym.map(n).to_numpy()), f.f.to_numpy()); print("funding coins", f.sym.nunique(), f.t.max())
if __name__ == "__main__":
    np.savez(H / "data/raw_dec.npz", O=O, C4=C4, QV=QV, F=F, last=last)
    rsi, E = indicators(C4); rk = ranks(QV, skip=D["b"]); sig = signals(C4, rsi, E[200], rk)
    for nm, kw in {"free": {}, "btc funding": dict(btc_fund=True), "nostop free": dict(stop=0)}.items():
        r, t, g = run(D, sig, detail=True, **kw); r.to_pickle(H / f"data/dec_{nm}.pkl"); t.to_pickle(H / f"data/dect_{nm}.pkl")
        d = r["2026-12"]; print(nm, "Dec %.2f%%" % (100 * ((1 + d).prod() - 1)), "all", stat(r))
        x = t[(t.h1 >= cut)].copy(); x["contrib"] = x.pnl; print(x.sort_values("ret").head(6)[["sym", "t0", "why", "ret", "contrib"]].to_string())
