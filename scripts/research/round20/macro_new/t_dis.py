"""Release says one thing, price does the other: who is right over the next hours?"""
import numpy as np, pandas as pd, net, warnings; warnings.filterwarnings("ignore")
ev = pd.read_parquet(net.D / "events.parquet"); ev = ev[ev.kind.notna() & ev.s.notna()]
def study(sym, regs, sgn=1, kinds=None, react=5, hor=(60, 120, 240, 480)):
    b = pd.read_parquet(net.D / f"m5_{sym}.parquet") if (net.D / f"m5_{sym}.parquet").exists() else None
    if b is None:
        b = pd.concat([pd.read_parquet(f, columns=["time", "open", "close"]) for f in sorted((net.D / "lse").glob(f"{sym}_*.parquet"))]); b.index = pd.to_datetime(b.time, utc=True).dt.tz_localize(None); b = b.sort_index()
    e = ev[ev.reg.isin(regs)]; e = e[e.kind.isin(kinds)] if kinds else e
    g = e.groupby("t").s.agg(["sum", "count", lambda x: x.abs().max()]); g.columns = ["s", "n", "mx"]; g = g[(g.s.abs() > .3)]; g["s"] *= sgn; ix = b.index; lo, lc = np.log(b.open.to_numpy()), np.log(b.close.to_numpy())
    i = ix.searchsorted(g.index); okk = (i > 0) & (i < len(ix) - 2); g, i = g[okk], i[okk]; near = (ix[i] - g.index) <= pd.Timedelta("5min"); g, i = g[near], i[near]; p0 = lc[i - 1]
    def at(m): j = np.minimum(ix.searchsorted(g.index + pd.Timedelta(minutes=m)), len(ix) - 1); return lo[j]
    a = at(react); g["rx"] = a - p0; scale = g.rx.abs().expanding(30).median().shift(1); g["z"] = g.rx / scale
    for h in hor: g[f"h{h}"] = (at(react + h) - a) * np.sign(g.rx) * 1e4
    return g
if __name__ == "__main__":
    out = []
    for nm, sym, regs, sg, k in (("EURUSD us", "EURUSD", ["US"], -1, None), ("EURUSD ea", "EURUSD", ["EA", "DE", "FR", "IT"], 1, None), ("GBPUSD gb", "GBPUSD", ["GB"], 1, None), ("GBPUSD us", "GBPUSD", ["US"], -1, None), ("USDJPY us", "USDJPY", ["US"], 1, None), ("AUDUSD au", "AUDUSD", ["AU"], 1, None), ("AUDUSD us", "AUDUSD", ["US"], -1, None), ("AUDUSD cn", "AUDUSD", ["CN"], 1, None), ("ES us grow", "ES", ["US"], 1, ["growth", "jobs"]), ("ES us infl", "ES", ["US"], -1, ["infl"]), ("NQ us infl", "NQ", ["US"], -1, ["infl"]), ("NQ us grow", "NQ", ["US"], 1, ["growth", "jobs"]), ("CL us grow", "CRUDEOIL", ["US"], 1, ["growth", "jobs"])):
        g = study(sym, regs, sg, k); c = np.sign(g.rx) * np.sign(g.s)
        for lab, m in (("agree", (c > 0)), ("disagree", (c < 0)), ("agree big", (c > 0) & (g.z.abs() > 1.5)), ("disagree big", (c < 0) & (g.z.abs() > 1.5))):
            q = g[m]; r = [nm, lab, len(q)]
            for h in (60, 120, 240, 480): y = q[f"h{h}"]; r += [y.mean(), y.mean() / y.std() * np.sqrt(len(y))]
            y = q.h240; r += [y[:"2021"].mean(), y["2022":].mean()]; out.append(r)
    o = pd.DataFrame(out, columns="set case n h60 t h120 t h240 t h480 t 17_21 22_26".split()).round(1); print(o.to_string(index=False))
