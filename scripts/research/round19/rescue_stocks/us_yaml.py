"""NASDAQ Gap Drift and Oversold Reversal as their YAMLs trade them, on point-in-time lists and on today's list; each trade beside SPY over the same bars. 5 bps a side. -> data/us_yaml.parquet"""
from us_feat import *
Z = setup(); U = Z["U"]; O, H, L, C, V = Z["O"], Z["H"], Z["L"], Z["C"], Z["DV"] / Z["raw"]; n = len(C); s = list(Z["sym"]).index("SPY"); lC = lag(C)
tr = np.fmax(H - L, np.fmax(abs(H - lC), abs(L - lC))); atr = pd.DataFrame(tr).ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean().to_numpy(); m20 = roll(C, 20, "mean", 20); rng = np.where(H > L, H - L, np.nan)
gap = (O / lC - 1 > .04) & (V / roll(V, 20, "mean", 20) > 3) & (C > O)
tp = (H + L + C) / 3; mt = roll(tp, 20, "mean", 20); md = np.nanmean([abs(lag(tp, i) - mt) for i in range(20)], 0) if False else sum(np.abs((lag(tp, i) if i else tp) - mt) for i in range(20)) / 20; cci = (tp - mt) / (.015 * md)
ch = C - lC; up = pd.DataFrame(np.where(ch > 0, ch, 0)).ewm(alpha=1 / 14, min_periods=14).mean().to_numpy(); dn = pd.DataFrame(np.where(ch < 0, -ch, 0)).ewm(alpha=1 / 14, min_periods=14).mean().to_numpy(); rsi = 100 - 100 / (1 + up / np.where(dn > 0, dn, np.nan))
hv = roll(np.log(C / lC), 20, "std", 20); pr = pd.DataFrame(hv).rolling(252, min_periods=252).rank(pct=True).to_numpy() * 100; wd = Z["dt"].weekday.to_numpy()[:, None]
ov = ((C - L) / rng < .1) & (cci < -150) & (pr > 60) & (rsi < 40) & ((C - m20) / roll(C, 20, "std", 20) < -1.5); fm = (wd == 4) | (wd == 0)
def trades(M, gd, T):
    out = []; Cf = C
    for j in np.where(M.any(0))[0]:
        busy = -1
        for t in np.where(M[:, j])[0]:
            e = t + 1
            if t <= busy or e >= n - 1 or not np.isfinite(O[e, j]): continue
            raw = O[e, j]; dist = (raw - (L[t, j] - .1 * atr[t, j])) if gd else 5 * atr[t, j]; tg = np.inf if gd else raw + 3 * atr[t, j]; q = False; x = None
            if dist <= 0: continue
            for u in range(e, min(n, e + T + 1)):
                if not np.isfinite(C[u, j]): x = C[u - 1, j]; u -= 1; break
                if q or u - e == T: x = O[u, j] if np.isfinite(O[u, j]) else C[u, j]; break
                if L[u, j] <= raw - dist: x = min(raw - dist, O[u, j]) if u > e else raw - dist; break
                if H[u, j] >= tg: x = max(tg, O[u, j]) if u > e else tg; break
                if not gd and C[u, j] > m20[u, j]: q = True
            if x is None: x, u = C[u, j], u
            net = x / raw * .9995 / 1.0005 - 1; out.append((t, e, u, j, net, net / (dist / raw), C[u, s] / O[e, s] - 1)); busy = u
    return pd.DataFrame(out, columns="t e x j net R spy".split())
today = np.isfinite(C) & Z["ndx"][-1][None, :]; res = []
for nm, M in {"NDX as it was": Z["ndx"], "NDX today's list": today, "S&P 500 as it was": Z["sp500"], "S&P 400+600 as it was": (Z["sp400"] | Z["sp600"])}.items():
    for r, sig, gd, T in (("gap", gap, 1, 20), ("gap40", gap, 1, 40), ("overs FriMon", ov & fm, 0, 126), ("overs all days", ov, 0, 126), ("overs Tue-Thu", ov & ~fm, 0, 126)):
        d = trades(sig & M & (Z["raw"] > 3), gd, T); d["u"] = nm; d["rule"] = r; d["day"] = Z["dt"][d.t]; d["y"] = d.day.dt.year; res.append(d); a, b = d[d.y < 2017], d[d.y >= 2017]
        f = lambda x: f"n{len(x):5d} net {100 * x.net.mean():5.2f}% R {x.R.mean():5.2f} win {100 * (x.net > 0).mean():3.0f} over SPY {100 * (x.net - x.spy).mean():5.2f}%" if len(x) > 20 else "-" * 50
        dd = b.groupby("t").apply(lambda q: (q.net - q.spy).mean()); print(f"{nm:22s} {r:15s} 05-16 {f(a)} | 17-26 {f(b)} day-t {dd.mean() / dd.std() * len(dd) ** .5:.1f}", flush=True)
pd.concat(res).to_parquet(D / "us_yaml.parquet")
fr = pd.DataFrame({"sp": (ov & Z["sp500"]).sum(1) / np.maximum(Z["sp500"].sum(1), 1), "wd": wd[:, 0]}, Z["dt"]); fr.to_parquet(D / "us_ovshare.parquet")
