"""Foreign Tide Leaders with nothing picked: average of windows. Offsets, delay, size, cost, random picks under the same gate, trades."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","fbuy","fsell"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs; C = m["C"]
def ingredients(v=5e9):
    u = (m["val20"] >= v) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); F = r(sum(r(net.rolling(n).sum()/val.rolling(n).sum()) for n in (60, 120, 180))); M = r(sum(r(C/C.shift(n)-1) for n in (60, 120))); return F, M, u
z = lambda n: (net.sum(axis=1).rolling(n).sum()/(fb+fs).sum(axis=1).rolling(n).sum()).rolling(500, min_periods=120).rank(pct=True); tide = (z(20)+z(40)+z(60))/3
if __name__ == "__main__":
    F, M, u = ingredients(); S = F*M; g = tide > .6; st = "2020-08-03"; rows = []; go = lambda nm, s, **k: lib.run(m, s, "t1 "+nm, rows, **{**dict(n=10, every=20, start=st, gate=g), **k})
    base = go("base", S); go("no gate", S, gate=None)
    for q in (.4, .5, .7): go(f"tide>{q}", S, gate=tide > q)
    for q in ((.6, .4), (.7, .5), (.6, .5)):
        a = tide.values; on = np.zeros(len(a), bool); s_ = False
        for i, x in enumerate(a): s_ = (x > q[0]) if not s_ else not (x < q[1]); on[i] = s_
        go(f"tide in>{q[0]} out<{q[1]}", S, gate=pd.Series(on, tide.index))
    for n in (5, 15, 20, 30): go(f"n{n}", S, n=n)
    for e in (5, 10, 40): go(f"every{e}", S, every=e)
    go("sig 1 day late", S.shift(1), gate=g.shift(1).fillna(False).astype(bool)); go("2x cost", S, cost=2.0); go("3x cost", S, cost=3.0)
    for v in (2e9, 1e10, 2e10): F2, M2, _ = ingredients(v); go(f"minval {v/1e9:.0f}bn", F2*M2, minval=v)
    go("1bn account", S, eq0=1e9); go("mom only", M); go("flow only", F); go("low flow x mom", (1-F)*M); go("F+M", F+M)
    print(pd.DataFrame(rows).to_string(index=False)); rng = np.random.default_rng(4); R = []
    for i in range(40): rs = pd.DataFrame(rng.random(u.shape), u.index, u.columns).where(u); q = lib.stat(lib.book(m, rs, n=10, every=20, start=st, gate=g, keep=3)[0]); R.append((float(q["cagr"]), float(q["sh"])))
    R = np.array(R); print("random stocks, same gate: cagr mean", R[:, 0].mean().round(1), "p90", np.quantile(R[:, 0], .9).round(1), "sharpe mean", R[:, 1].mean().round(2), "p90", np.quantile(R[:, 1], .9).round(2), "max", R[:, 1].max().round(2)); lib.log("luck", "t1 random stocks same gate", "40 draws", str(R.mean(0)))
    x, t, to = lib.book(m, S, n=10, every=20, start=st, gate=g); print("trades", len(t), "win", round((t.ret > 0).mean()*100), "avg", round(t.ret.mean()*100, 1), "median", round(t.ret.median()*100, 1), "top10 share", round(t.ret.nlargest(10).sum()/t.ret.sum(), 2), "gate spells", int((g.astype(int).diff() == 1).sum())); print(t.sort_values("ret").tail(8)[["code","in","out","ret"]].round(2).to_string(index=False))
