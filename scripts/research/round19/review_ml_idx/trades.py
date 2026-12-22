"""Where the lab's scores earn: biggest trades, bad bars inside trades, dead names, and rows only my universe has."""
from cross import *
g = np.load(ME / "data/facts.npz")["br50"]; S = lab(); mine, _ = load("a")
d = np.isfinite(mine) & ~np.isfinite(S); print("mine-only rows by year", pd.Series(d.sum(1), index=days.year).groupby(level=0).sum().loc[2010:].to_dict())
cn = pd.Series(d[days.year >= 2020].sum(0), index=names).sort_values(ascending=False).head(6); print("top names", cn.to_dict())
yh = set(pd.read_parquet(ME.parents[1] / "round14/w1_idx_bear/cache/panel.parquet", columns=["sym"], filters=[("day", ">=", pd.Timestamp("2026-06-01"))]).sym.str[4:]); gone = [k for k, n in enumerate(names) if n not in yh]; print("names not on Yahoo now:", len(gone))
lr = np.abs(np.diff(np.log(Cf), axis=0, prepend=np.log(Cf[:1])))
for nm, K in (("ten", dict()), ("three", dict(n=3, keep=12, use_gate=False))):
    lg = []; r = sim(S, g, **K, log=lg); t = pd.DataFrame(lg, columns="buy sell name ret w".split()); t = t.sort_values("ret", ascending=False)
    bad = [max(lr[days.get_loc(a) + 1:days.get_loc(b) + 1, list(names).index(n)].max(), 0) > .45 for a, b, n in zip(t.buy, t.sell, t.name)]
    print(nm, len(t), "trades mean/median/win", t.ret.mean().round(3), t.ret.median().round(3), (t.ret > 0).mean().round(2), "mean without best 5%", t.ret.iloc[int(len(t) * .05):].mean().round(3), "with a jump over 45%:", sum(bad))
    print(t.head(9).assign(buy=t.buy.dt.date, sell=t.sell.dt.date).to_string(index=False))
    top = [list(names).index(n) for n in t.groupby("name").ret.sum().nlargest(10).index]; print("  never its ten best names", stat(sim(S, g, **K, ban=set(top)), 0))
    print("  2020-26 all names", stat(sim(S, g, **K, start="2020-01-02")), "\n  2020-26 without names now gone", stat(sim(S, g, **K, start="2020-01-02", ban=set(gone))), "\n  dead holdings lose all after 60 idle sessions", stat(sim(S, g, **K, dead=1.), 0))
