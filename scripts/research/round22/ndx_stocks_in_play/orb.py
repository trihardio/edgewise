"""Opening range break, pullback, gap follow and fade on stocks in play, 1-minute bars, stop orders filled at the worse of level and bar open. Gross bps and R, day-clustered t."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
z = np.load(D / "grid.npz"); e = pd.read_parquet(D / "grid_ev.parquet"); g = {k: z[k].astype("float64") for k in ("o", "h", "l", "c", "v")}; es = z["ESo"]; esc = z["ESc"][:, 399]
ok = (e["last"] >= 330).values & (e["first"] <= 11).values & ((e.sc.values / np.maximum(e.sc.values, 1e-9)) > 0); e["ov5"] = g["v"][:, 10:15].sum(1) * g["c"][:, 14] / e.sc / (e.adv * .4)
atr = (e.atr * e.pc * e.sc).values; N = len(e); R = np.arange(N); T0 = 10
def stat(x, q): 
    s = pd.Series(x[q]); s = s[np.isfinite(s)]; d = e.d[s.index] if False else e.d.values[np.flatnonzero(q)][np.isfinite(x[q])]; mu = s.mean(); r = pd.Series(s.values - mu).groupby(d).sum(); return mu, mu / (np.sqrt((r ** 2).sum()) / len(s)), len(s)
def brk(n, side, stop, ent=None):
    """side +1/-1 array; stop: 'or' other end of the range, or a multiple of ATR. Returns hedged-free return, R, entry index"""
    a = T0 + n; hi = g["h"][:, T0:a].max(1); lo = g["l"][:, T0:a].min(1); L = side > 0; lv = np.where(L, hi, lo); H = g["h"][:, a:]; W = g["l"][:, a:]
    hit = np.where(L[:, None], H > lv[:, None], W < lv[:, None]); hit[:, 385 - a:] = False; t = np.where(hit.any(1), hit.argmax(1), -1); i = t + a; oi = g["o"][R, np.minimum(i, 399)]; en = np.where(L, np.maximum(oi, lv), np.minimum(oi, lv))
    st = np.where(L, lo, hi) if stop == "or" else en - side * stop * atr; k = np.arange(400)[None, :]; bad = np.where(L[:, None], g["l"] <= st[:, None], g["h"] >= st[:, None]) & (k >= i[:, None])
    sh = bad.any(1); j = bad.argmax(1); oj = g["o"][R, j]; same = j == i; ex = np.where(sh, np.where(same, st, np.where(L, np.minimum(oj, st), np.maximum(oj, st))), g["c"][:, 399]); r = side * (ex / en - 1); r[t < 0] = np.nan; rk = np.abs(en - st) / en
    return r, r / np.maximum(rk, 1e-4), i, sh, rk
if __name__ == "__main__":
    P = e.tag.str.contains("P").values & ok; up = e.xg.values > 0; out = []
    grp = {"P all": P, "P earnings": P & e.er.values, "P no news": P & (e.k8 == 0).values, "P ov5>10%": P & (e.ov5 > .10).values, "P ov5>25%": P & (e.ov5 > .25).values, "S shorts": e.tag.str.contains("S").values & ok, "up gap": P & up, "down gap": P & ~up}
    for n in (5, 15, 30):
        fc = np.sign(g["c"][:, T0 + n - 1] - g["o"][:, T0]); 
        for nm, side in (("first candle", np.where(fc == 0, 1, fc)), ("with gap", np.where(up, 1, -1)), ("against gap", np.where(up, -1, 1)), ("long", np.ones(N)), ("short", -np.ones(N))):
            for stop in ("or", .1, .25, 1.0):
                r, rr, i, sh, rk = brk(n, side, stop)
                for gn, q in grp.items():
                    q = q & np.isfinite(r); 
                    if q.sum() > 100: m = stat(r, q); out.append((n, nm, stop, gn, round(m[0] * 1e4, 1), round(m[1], 1), m[2], round(np.nanmean(rr[q]), 3), round((r[q] > 0).mean() * 100, 1), round(sh[q].mean() * 100), round(np.median(rk[q]) * 1e4)))
    o = pd.DataFrame(out, columns="range side stop group bps t n R win stopped risk_bps".split()); o.to_csv(D / "orb1.csv", index=False); print(len(o))
    print(o.sort_values("t").tail(12).to_string(index=False)); print(o[(o.side == "first candle") & (o.group.isin(["P all", "P ov5>25%"]))].to_string(index=False))
