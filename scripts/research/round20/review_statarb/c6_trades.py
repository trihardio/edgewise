"""Crash Net: which trades carry the money, are their bars sane, luck test by moving the fill days, market exposure."""
import numpy as np, pandas as pd
from c3_sim import *
from c5_picks import OWN, LAB
e = load(); yr = idx.year.to_numpy(); L = Path(__file__).resolve().parents[1] / "statarb/data"
C = pd.read_csv(L / "coins.csv"); pos = {s: i for i, s in enumerate(C.symbol)}; Oh = np.load(L / "open.npy", mmap_mode="r"); H0 = int(pd.Timestamp("2019-12-01").timestamp()) // 3600
btc = pd.Series(np.asarray(Oh[pos["BTCUSDT"]], float)[::24], pd.date_range("2019-12-01", periods=Oh.shape[1] // 24)); b = (btc.shift(-1) / btc - 1).reindex(idx).fillna(0).to_numpy()
rng = np.random.default_rng(0)
for nm, P in (("own", OWN), ("lab", LAB)):
    T = []; r = np.zeros(ND)
    for y, p in P.items():
        q, t = sim(e, *p, trades=True); r[yr == y] = q[yr == y]; T.append(t[pd.to_datetime(t.ts, unit="s").dt.year == y])
    t = pd.concat(T).reset_index(drop=True); t["pnl"] = t.ret * t.w * 100; t["day"] = pd.to_datetime(t.ts, unit="s").dt.strftime("%Y-%m-%d"); t["depth"] = 1 - t.lim / t.ref; t["below"] = 1 - t.low / t.lim
    d = t.groupby("day").agg(n=("sym", "nunique"), pnl=("pnl", "sum")); print(nm, "best days", d.nlargest(8, "pnl").round(1).to_dict("index")); print(" worst days", d.nsmallest(6, "pnl").round(1).to_dict("index"))
    print(" top trades\n", t.nlargest(8, "pnl")[["day", "sym", "depth", "below", "ret", "w", "pnl", "qv"]].round(3).to_string(index=False)); print(" sum pnl", round(t.pnl.sum(), 1), "top 20 trades", round(t.pnl.nlargest(20).sum(), 1), "bar $ quartiles", t.qv.quantile([.05, .25, .5]).round(-3).tolist(), "trade-through quartiles", t.below.quantile([.25, .5, .75]).round(4).tolist(), "bars with zero volume", int((t.qv == 0).sum()))
    k = yr > 2020; x = r[k]; Z = np.stack([np.ones(k.sum()), b[k]], 1); c, *_ = np.linalg.lstsq(Z, x, rcond=None); res = x - Z @ c; se = np.sqrt(res.var() * np.linalg.inv(Z.T @ Z)[0, 0]); print(" beta BTC", round(c[1], 3), "alpha/yr", round(c[0] * 36500, 1), "t", round(c[0] / se, 2), "BTC same vol cagr", round(stats(b[k] * x.std() / b[k].std())["cagr"], 1))
    t["i"] = t.sym.map(pos); z = t[t.i.notna()]; i = z.i.astype(int).to_numpy(); h = (z.ts // 3600 - H0).to_numpy(); hold = np.maximum(((z.end - z.ts) // 3600).to_numpy(), 1); dy = z.ts // 86400; ud = dy.unique(); w = z.w.to_numpy(); s = []
    for n in range(300):
        sh = dict(zip(ud, rng.integers(-30, 31, len(ud)) * 24)); a = h + dy.map(sh).to_numpy(); a = np.clip(a, 0, Oh.shape[1] - 30); g = np.asarray(Oh[i, a + hold], float) / np.asarray(Oh[i, a], float) - 1 - .003; s.append(np.nansum(np.clip(g, -.9, 5) * w) * 100)
    print(" random days: mean", round(np.mean(s), 1), "95%", round(np.quantile(s, .95), 1), "max of 300", round(max(s), 1), "vs", round(t.pnl.sum(), 1))
