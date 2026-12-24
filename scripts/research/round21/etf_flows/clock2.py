"""Rolling proof and luck checks of the crowd clock."""
from clock import *
W, B = pd.read_pickle(D / "clockW.pkl"), pd.read_pickle(D / "clockB.pkl").astype(float); rfb = rf.reindex(B.index); ex = B.sub(rfb, axis=0); bh = {u: oo[u].reindex(B.index) for u in ("NDX", "SPX")}
def rep(n, r, b):
    e = r - rfb.reindex(r.index); be = (b - rfb).reindex(r.index); k = r.std() / b.reindex(r.index).std(); lv = rfb.reindex(r.index) + be * k - max(k - 1, 0) * .005 / 252
    y = lambda x: ((1 + x).groupby(x.index.year).prod() - 1) * 100
    print(f"{n:28}", st(r), "exSh", st(e)["sharpe"], "alpha", nw(e, be), "| hold", st(b.reindex(r.index)), "| hold same vol", st(lv), "\n    ", y(r).round(0).astype(int).to_dict()); return e
def roll(cols, score="sharpe", top=.1, start=2011, WW=W, tgt=None, c=5e-4):
    BB = B[cols] if c == 5e-4 else pd.DataFrame({k: money(W[k], k[:3], c).reindex(B.index) for k in cols}); E = BB.sub(rfb, axis=0); out, ww = [], []
    for y in range(start, 2027):
        p_ = E[:f"{y-1}"]; s = p_.mean() / p_.std(); q = s.nlargest(max(1, int(len(cols) * top))).index; out.append(BB.loc[str(y), q].mean(axis=1)); ww.append(pd.DataFrame({u: W.loc[str(y), [i for i in q if i[:3] == u]].sum(axis=1) / len(q) for u in ("NDX", "SPX")}))
    return pd.concat(out), pd.concat(ww)
if __name__ == "__main__":
    N, S = [c for c in B if c[:3] == "NDX"], [c for c in B if c[:3] == "SPX"]; mixb = (bh["NDX"] + bh["SPX"]) / 2
    r, w = roll(N + S); rep("both, top 10%", r, mixb); w.to_pickle(D / "clock_w.pkl"); r.to_pickle(D / "clock_r.pkl")
    rep("QQQ, top 10%", roll(N)[0], bh["NDX"]); rep("SPY, top 10%", roll(S)[0], bh["SPX"]); rep("QQQ, single best", roll(N, top=0)[0], bh["NDX"]); rep("QQQ, all 384 averaged", B[N]["2011":].mean(axis=1), bh["NDX"]); rep("both, 2x costs", roll(N + S, c=1e-3)[0], mixb)
    for nm, cols in (("QQQ", N), ("SPY", S)):  # is it only the price trend? the same rule driven by the price instead of the crowd
        t = nm == "QQQ" and "NDX" or "SPX"; a = ex[cols].mean(axis=1); e = {}
        for n, th, lv, h in itertools.product((5, 10, 20, 40), (.25, .5, 1), LV, (1, 5)):
            x = O[t].pct_change(n, fill_method=None); z = (x - x.rolling(500, min_periods=120).mean()) / x.rolling(500, min_periods=120).std(); e[n, th, lv, h, 0] = money(pos(-z, th, lv, h), t); e[n, th, lv, h, 1] = money(pos(z, th, lv, h), t)
        e = pd.DataFrame(e).reindex(B.index).sub(rfb, axis=0); tr, dp = e.xs(0, axis=1, level=4).mean(axis=1), e.xs(1, axis=1, level=4).mean(axis=1); vm = (.01 / vol[t]).clip(upper=2).reindex(B.index) * (bh[t] - rfb); hx = bh[t] - rfb
        print(nm, "crowd rule alpha", nw(a, hx), "with trend rule", nw(a, pd.concat([hx, tr], axis=1)), "with dip rule", nw(a, pd.concat([hx, dp], axis=1)), "with vol sizing", nw(a, pd.concat([hx, vm], axis=1)), "| trend rule itself", nw(tr, hx), "dip", nw(dp, hx))
    rng = np.random.default_rng(1); base = W["NDX|index|20|0.5|(2, 1, 0)|5"]; hx = (bh["NDX"] - rfb); obs = nw(money(base, "NDX").reindex(B.index) - rfb, hx)
    a = W[N].mean(axis=1); av = lambda w: nw((w * bh["NDX"] + (1 - w) * rfb - w.diff().abs() * 5e-4 - rfb), hx)[0]; o = av(a); sim = [av(pd.Series(np.roll(a.values, int(k)), a.index)) for k in rng.integers(120, len(a) - 120, 500)]; print("average QQQ clock, 500 circular shifts: alpha", o, "beaten by %.3f" % np.mean(np.array(sim) >= o), "sim 5/50/95", np.percentile(sim, [5, 50, 95]).round(1))
    print("time in each corner", (z_("index", 20)["2008":] < -.5).mean().round(2), (z_("index", 20)["2008":] > .5).mean().round(2), "episodes of leaving", int(((z_("index", 20)["2008":] < -.5).astype(int).diff() == 1).sum()))
