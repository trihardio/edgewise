"""Stocks at IDX's Rp 50 floor. Event map: buy next open + 1 tick after a trigger, sell at open - 1 tick after H sessions or trail."""
import numpy as np, pandas as pd, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
p = pd.read_parquet(R / "rescue_stocks/data/panel_off.parquet"); p["day"] = pd.to_datetime(p.day)
g = {k: p.pivot(index="day", columns="sym", values=k) for k in ("open", "high", "low", "close", "volume", "raw")}
C, O, H, L, V, W = (g[k] for k in ("close", "open", "high", "low", "volume", "raw")); f = (W / C); Oa, Ha, La = O * f, H * f, L * f    # raw prices
Cf = W.ffill(); val = (W * V).fillna(0); v20 = val.rolling(20).mean(); n = len(W); tick = lambda x: 1. if x < 200 else 2. if x < 500 else 5. if x < 2000 else 10. if x < 5000 else 25.
low = Cf.rolling(250, min_periods=1).min() < 50; at = (Cf == 50); at20 = at.rolling(20, min_periods=15).mean()
ihsg = None
def ev(M, Hd, trail=None, k=1.):
    M = M.fillna(False).to_numpy(bool); o, h, l, c = Oa.to_numpy(), Ha.to_numpy(), La.to_numpy(), Cf.to_numpy(); fr = f.ffill().to_numpy(); out = []
    for j in np.where(M.any(0))[0]:
        busy = -1
        for t in np.where(M[:, j])[0]:
            if t <= busy: continue
            e = t + 1
            if e >= n or not np.isfinite(o[e, j]) or o[e, j] <= 0: continue
            if l[e, j] == h[e, j] and o[e, j] > c[t, j] * 1.08: continue        # locked at the upper limit
            b = (o[e, j] + k * tick(o[e, j])) * (1 + k * .0015); pk = c[t, j]; x = None
            for s in range(e, n):
                pk = max(pk, c[s, j]); done = s - e >= Hd - 1 or (trail and c[s, j] < pk * (1 - trail))
                if done:
                    for z in range(s + 1, n):
                        if np.isfinite(o[z, j]) and h[z, j] > l[z, j] or (np.isfinite(o[z, j]) and o[z, j] > c[z - 1, j] * .95 and V.iat[z, j] > 0 and o[z,j] > 50): x = (z, o[z, j] - k * tick(o[z, j])); break
                    break
            if x is None: x = (n - 1, c[n - 1, j] * .9 if c[n - 1, j] else 0)
            adj = fr[e, j] / fr[x[0], j] if np.isfinite(fr[x[0], j]) else 1      # split factor
            r = x[1] * (1 - k * .0025) / b * adj - 1; out.append((t, j, e, x[0], r)); busy = x[0]
    return pd.DataFrame(out, columns="t j e x r".split())
def show(nm, d):
    if len(d) < 5: print(nm, len(d)); return
    y = W.index[d.t].year; print(f"{nm:46} n{len(d):5} mean{100*d.r.mean():7.2f} med{100*d.r.median():7.2f} win{100*(d.r>0).mean():5.0f} no5best{100*np.sort(d.r)[:-max(1,len(d)//20)].mean():7.2f} | " + " ".join(f"{a}:{100*b.mean():+.1f}({len(b)})" for a, b in d.r.groupby(y)))
if __name__ == "__main__":
    ok = ~low & (Cf < 5000)
    leave = (at20.shift(1) >= .5) & (Cf > 50) & at.shift(1, fill_value=False) & ok
    for fl in (1e8, 1e9):
        for nm, M in {"leave": leave, "leave big (>=54)": leave & (Cf >= 54), "leave vol x5": leave & (val > 5 * v20.shift(1)), "at50 vol x5": at & (at20 >= .5) & (val > 5 * v20.shift(1)) & ok, "any 20d high <100": (Cf > Cf.shift(1).rolling(20).max()) & (Cf < 100) & ok}.items():
            for Hd, tr in ((5, None), (20, None), (60, .25)): show(f"{nm} val>{fl:.0e} H{Hd} tr{tr}", ev(M & (val > fl), Hd, tr))
