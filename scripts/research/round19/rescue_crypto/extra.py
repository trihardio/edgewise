"""Last angles: mirrors of the steadiest losers as accounts, an alt-season gate, crash rebound on top, random entries with the stop."""
import sys
from common import *
import meta as ME, trades_book as T
pd.set_option("display.width", 220)
nm = ME.names; g, f, bh, c, act = (ME.A[:, i] for i in range(5)); fmt = lambda s: {k: v if isinstance(v, str) else round(float(v), 2) for k, v in s.items()}
for n in ("1h:pump_S|1-40|24", "1h:lo24_S|1-40|24", "1h:donch20_S|1-40|24", "1d:blowoff_S|41-100|168", "1h:volspike_S|101-250|72", "4h:volspike_S|1-40|24"):
    i = nm.index(n); long0 = g[i] - f[i]
    print(f"mirror of {n:26s} before costs", fmt(ME.stats(long0)), "| after", fmt({k: v for k, v in ME.stats(long0 - c[i]).items() if k != 'yrs'}), "| against BTC, after", round(float(ME.sr(long0 - bh[i] - c[i] - act[i] * 1.4e-3)), 2))
import rally as Q
from stops import stopped
def world(lab, a, idxr):
    m = Q.signals(60, 200, 40); base = T.account(T.slots(stopped(m, .5), 20), 20, -1, 1) * .5; print(lab, "base", fmt(T.stat(base, a)))
    ratio = (1 + idxr).cumprod()
    for n in (30, 60, 100):
        on = (ratio < ratio.rolling(n, min_periods=20).mean()); d = on.reindex(T.idx[np.maximum(m.e.to_numpy() - 25, 0)].floor("D")).fillna(False).to_numpy()
        print(lab, f"alts under their {n}-day mean against BTC", fmt(T.stat(T.account(T.slots(stopped(m[d], .5), 20), 20, -1, 1) * .5, a)), "| off:", round(T.stat(T.account(T.slots(stopped(m[~d], .5), 20), 20, -1, 1) * .5, a)["sr"], 2))
    x = pd.concat([Q.signals(60, 200, 40, trig=False), Q.signals(60, 200, 40, "L", trig=False)]); rng = np.random.default_rng(3); s = []
    for i in range(20):
        y = x.sample(len(m), random_state=100 + i); y["o"] = rng.random(len(y)); s.append(T.stat(T.account(T.slots(stopped(y.sort_values(["e", "o"]), .5), 20), 20, -1, 1) * .5, a)["sr"])
    print(lab, "random entries, any coin, same stop: SR mean", round(np.mean(s), 2), "best of 20", round(max(s), 2))
mk = T.mk; r = (mk["mkt"] - mk["btc"]).groupby(mk.index.floor("D")).sum(); world("perp", "2020-07", r)
x = T.prep(pd.read_parquet(DATA / "yaml_trades.parquet").query("rule=='crash_v2' and orig==1 and rank<=100")); y = T.slots(x, 20); cr, ex = T.account(y, 20, 1, 0, detail=True)
print("crash rebound top 100", fmt(T.stat(cr, "2021")), "money in use", round(ex["2021":].mean(), 3)); ch = pd.read_pickle(DATA / "chain_s.pkl")[10]; ch = ch[ch.index >= "2021"]
print("corr with bounce chain", round(cr["2021":].corr(ch), 2), "| chain + crash rebound on top", fmt(T.stat(ch + cr["2021":], "2021")))
import fresh_spot as FS
q = pd.DataFrame(FS.px[:, ::24].T, FS.days[:FS.px[:, ::24].shape[1]]).astype(float); rk = FS.rank.reindex(q.index).shift(1).to_numpy() <= 40; ra = q.pct_change(fill_method=None).where(rk).clip(-.9, 2).mean(axis=1) - pd.Series(FS.T.btc[::24], q.index).pct_change()
world("spot", "2018-01", ra.shift(-1).fillna(0))
