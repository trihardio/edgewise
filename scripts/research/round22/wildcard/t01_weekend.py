"""Stock perps trade all weekend while the shares do not. Does Monday undo or continue the weekend move?"""
import glob, os, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parents[2] / "round19/frontier/data/tradfi"
out = []
for f in sorted(D.glob("*.parquet")):
    x = pd.read_parquet(f, columns=["o", "c", "qv", "fund"]); x.index = pd.DatetimeIndex(x.index).tz_localize(None); x = x[~x.index.duplicated()]
    v = x.qv.rolling(24 * 14, min_periods=100).sum() / 14
    for sun in pd.date_range(x.index[0].normalize(), x.index[-1], freq="W-SUN"):
        g = lambda ts: x.o.get(ts, np.nan)
        fri, sn, m0, mo, tu = sun - pd.Timedelta(hours=26), sun + pd.Timedelta(hours=21), sun + pd.Timedelta(hours=25), sun + pd.Timedelta(hours=39), sun + pd.Timedelta(hours=45)
        out.append((f.stem, sun, g(fri), g(sn), g(m0), g(mo), g(tu), v.get(fri, np.nan), x.fund.loc[fri:sn].sum()))
d = pd.DataFrame(out, columns="s sun fri sn m0 mo tu v fund".split()).dropna(subset=["fri", "sn", "mo"])
d.to_parquet(Path(__file__).parent / "data/t01.parquet")
print("names", d.s.nunique(), "weekends", d.sun.nunique(), d.sun.min().date(), d.sun.max().date())
d["w"] = d.sn / d.fri - 1; d["n"] = d.mo / d.sn - 1; d["n2"] = d.tu / d.sn - 1; d = d[(d.w.abs() < .4) & (d.n.abs() < .4)]
for lo in (1e6, 5e6, 2e7):
    q = d[d.v > lo]; g = q.groupby("sun"); q = q.assign(wx=q.w - g.w.transform("mean"), nx=q.n - g.n.transform("mean"), n2x=q.n2 - g.n2.transform("mean"))
    bt = q.groupby("sun").apply(lambda z: pd.Series({"b": (z.wx * z.nx).sum() / (z.wx ** 2).sum(), "ls": -(np.sign(z.wx) * z.nx * (z.wx.abs() > .01)).sum() / max((z.wx.abs() > .01).sum(), 1), "ls2": -(np.sign(z.wx) * z.n2x * (z.wx.abs() > .01)).sum() / max((z.wx.abs() > .01).sum(), 1), "k": (z.wx.abs() > .01).sum(), "mw": z.w.mean(), "mn": z.n.mean(), "N": len(z)}))
    t = lambda s: s.mean() / s.std() * len(s) ** .5
    print(f"vol>{lo:.0e} wknds {len(bt)} names {bt.N.mean():.0f} | slope {bt.b.mean():.2f} t {t(bt.b):.1f} | fade >1% per name {bt.ls.mean()*1e4:.0f}bp t {t(bt.ls):.1f}, to Mon close {bt.ls2.mean()*1e4:.0f}bp t {t(bt.ls2):.1f}, names {bt.k.mean():.0f} | market corr(w,next) {bt.mw.corr(bt.mn):.2f} mean w {bt.mw.mean()*1e4:.0f} next {bt.mn.mean()*1e4:.0f}bp")
    print("  by quarter", (bt.ls.groupby(bt.index.to_period("Q")).mean() * 1e4).round(0).to_dict())
