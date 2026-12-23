"""Other ways to read the foreign tide: breadth of foreign buying, big caps only, winsorised, share of value; circular-shift p on the equal-weight market and on flow+momentum."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","listed","fbuy","fsell"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs; T = (fb+fs).sum(axis=1)
u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); C = m["C"]; mc = m["listed"].ffill()*m["close"].ffill(); rk = mc.where(u).rank(axis=1, ascending=False); P = lambda s, L=500: s.rolling(L, min_periods=120).rank(pct=True)
w = net.clip(upper=T*.02, lower=-T*.02, axis=0).sum(axis=1); ex = net.where(rk > 10, 0).sum(axis=1); exT = (fb+fs).where(rk > 10, 0).sum(axis=1); V = val.sum(axis=1); F = {}
for n in (20, 40, 60):
    pos = (net.rolling(n).sum() > 0).where(u); F[f"value{n}"] = P(net.sum(axis=1).rolling(n).sum()/T.rolling(n).sum()); F[f"breadth{n}"] = P(pos.sum(axis=1)/u.sum(axis=1)); F[f"wins{n}"] = P(w.rolling(n).sum()/T.rolling(n).sum()); F[f"ex10_{n}"] = P(ex.rolling(n).sum()/exT.rolling(n).sum()); F[f"pctval{n}"] = P(net.sum(axis=1).rolling(n).sum()/V.rolling(n).sum())
F["mean20_60"] = (F["value20"]+F["value40"]+F["value60"])/3; F["value+breadth"] = (F["value40"]+F["breadth40"])/2; F["mom_ew40"] = P((1+m["mkt"]).cumprod().pct_change(40))
B = {"ew": m["mkt"], "fxm10": lib.book(m, r(net.rolling(120).sum()/val.rolling(120).sum())*r(C/C.shift(120)-1), n=10, start="2020-08-03")[0]}; rng = np.random.default_rng(2); rows = []; sh = lambda y: y.mean()/y.std()*244**.5
for bn, b in B.items():
    b = b[b.index >= "2020-08-03"].fillna(0)
    for fn, z in F.items():
        for q in (.5, .6, .7):
            p = (z > q).reindex(b.index).fillna(False).astype(float).values; p = np.r_[0, 0, p[:-2]]; x = pd.Series(b.values*p-np.abs(np.diff(np.r_[0, p]))*.006, b.index); nul = [sh(b.values*y-np.abs(np.diff(np.r_[0, y]))*.006) for y in (np.roll(p, s) for s in rng.integers(60, len(p)-60, 500))]
            rows.append(dict(b=bn, f=fn, q=q, on=p.mean(), cagr=float(lib.stat(x)["cagr"]), sh=sh(x), dd=float(lib.stat(x)["dd"]), a=sh(x[:"2023-06"]), bb=sh(x["2023-07":]), p=np.mean(np.array(nul) >= sh(x)))); lib.log("gate", f"s10 {bn} {fn}>{q}", "circular shift", f"sharpe {sh(x):.2f} p {rows[-1]['p']:.3f}")
d = pd.DataFrame(rows).round(2); print(d.pivot_table(index="f", columns=["b", "q"], values=["sh"]).round(2).to_string()); print(d.pivot_table(index="f", columns=["b"], values=["p", "a", "bb", "dd", "cagr"]).round(2).to_string())
