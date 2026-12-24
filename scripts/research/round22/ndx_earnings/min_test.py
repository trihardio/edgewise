"""Does the read-across survive a real fill? Minute bars (data/min, months drawn at random): entry at 09:30, 09:31, 09:32, 09:35, 09:45, 10:00, 10:30, exit 15:59, hedged with beta x QQQ over the same minutes. And the signal rebuilt from prices before 09:25."""
from lab import *
import glob
fs = sorted(glob.glob(str(D / "min/*.parquet"))); m = pd.concat([pd.read_parquet(f) for f in fs]); print("months", len(fs), "rows", len(m), [Path(f).stem for f in fs]); m["s"] = m.s.str.replace(".", "-", regex=False); m = m.drop_duplicates(["d", "s", "k"]).sort_values(["d", "s", "k"]); sm = {s: i for i, s in enumerate(ys)}; dm = {str(d): i for i, d in enumerate(days)}
E_ = (570, 571, 572, 575, 585, 600, 630); g = m[(m.k >= 570) & (m.k <= 640)]; P0 = {}
for e in E_: x = g[(g.k >= e) & (g.k <= e + (0 if e == 570 else 4))].groupby(["d", "s"]).open.first(); P0[e] = x
x = pd.DataFrame(P0); x["cl"] = m[(m.k >= 950) & (m.k <= 959)].groupby(["d", "s"]).close.last(); x["pm"] = m[(m.k <= 564) & (m.volume > 0)].groupby(["d", "s"]).close.last(); x["pmv"] = m[m.k <= 564].groupby(["d", "s"]).volume.sum(); x["v5"] = m[(m.k >= 570) & (m.k < 575)].assign(u=lambda z: z.close * z.volume).groupby(["d", "s"]).u.sum(); x = x.reset_index(); x["t"] = x.d.map(dm); Q = x[x.s == "QQQ"].set_index("t"); x["q"] = x.s.map(sm); x = x[x.q.notna()]; x["q"] = x.q.astype(int); t, q = x.t.values, x.q.values
OO = np.array(O); x["yo"] = OO[t, q]; x["err"] = x[570] / x.cl / x.yo - 1; print("bar open against Yahoo's open: median abs %.1f bps, mean %.1f, share over 1%% %.3f" % (1e4 * x.err.abs().median(), 1e4 * x.err.clip(-.05, .05).mean(), (x.err.abs() > .01).mean()))
be = np.nan_to_num(np.array(np.load(D / "beta.npy", mmap_mode="r"))[t - 1, q], nan=1.)
for e in E_: x[f"r{e}"] = (x.cl / x[e] - 1) - be * (Q.cl / Q[e] - 1).reindex(t).values
r = pd.read_parquet(D / "ra4.parquet", columns=["t", "q", "sg", "oc", "mc", "dv", "y", "own", "sd"]); v = r.merge(x, on=["t", "q"]); s = np.sign(v.sg); v = v[(x_ok := v.r570.abs() < .4)]; s = s[x_ok]; print("joined", len(v), "signal rows; |s|>2.5:", int((v.sg.abs() > 2.5).sum()), "days", v[v.sg.abs() > 2.5].t.nunique())
def tab(lab, m_):
    o = []; g = v[m_]; ss = s[m_]
    a = tstat(ss * g.oc.clip(-.2, .2), g.t); o.append("daily table %+.0f(%.1f)" % (1e4 * a[0], a[1]))
    for e in E_: a = tstat((ss * g[f"r{e}"]).clip(-.2, .2), g.t); o.append("%d:%02d %+.0f(%.1f)" % (e // 60, e % 60, 1e4 * a[0], a[1]))
    print(f"{lab:26s} n {len(g):5d} d {g.t.nunique():4d}", " ".join(o), flush=True)
A_ = v.sg.abs()
for lab, m_ in (("all > 2.5", A_ > 2.5), ("long > 2.5", v.sg > 2.5), ("short < -2.5", v.sg < -2.5), ("> 4", A_ > 4), ("1.5 to 2.5", A_.between(1.5, 2.5)), ("> 2.5 $20-50m a day", (A_ > 2.5) & (v.dv < 5e7)), ("> 2.5 $50-200m", (A_ > 2.5) & v.dv.between(5e7, 2e8)), ("> 2.5 $200m+", (A_ > 2.5) & (v.dv > 2e8)), ("> 2.5 to 2019", (A_ > 2.5) & (v.y < 2020)), ("> 2.5 2020+", (A_ > 2.5) & (v.y >= 2020))): tab(lab, m_)
v.to_parquet(D / "min_join.parquet")
print("first minutes of a > 2.5 name, in the direction of the signal, hedged bps:", " ".join("%d-%d %+.1f" % (a - 570, b - 570, 1e4 * (s * (v[f"r{a}"] - v[f"r{b}"]))[A_ > 2.5].clip(-.1, .1).mean()) for a, b in zip(E_[:-1], E_[1:])))
# the reporters themselves: size of the opening gap from the daily table (known at 09:30), move from each entry minute to 15:59
k = events(); k = k[k.prt & k.when.isin(["A", "B"]) & (k.mc >= 2e9) & (k.p >= 5)][["rd", "q", "sd", "y", "mc", "x0", "nas"]].rename(columns={"rd": "t"}); k["gz"] = (k.x0 - np.array(oc())[k.t.values, k.q.values]) / k.sd.clip(.008); w = k.merge(x, on=["t", "q"]); print("reporters with minutes", len(w), "Yahoo open wrong by 1%+ against the bar:", round((w.err.abs() > .01).mean(), 3), "median abs error bps", round(1e4 * w.err.abs().median(), 1))
for lab, m_ in (("gap < -6 sd", w.gz < -6), ("gap -6..-4", w.gz.between(-6, -4)), ("gap -4..-2", w.gz.between(-4, -2)), ("gap -2..2", w.gz.between(-2, 2)), ("gap 2..4", w.gz.between(2, 4)), ("gap 4..6", w.gz.between(4, 6)), ("gap > 6", w.gz > 6), ("|gap| > 4", w.gz.abs() > 4)):
    o = []
    for e in E_: g = w[m_ & np.isfinite(w[f"r{e}"]) & (w[f"r{e}"].abs() < .4)]; a = tstat(g[f"r{e}"].clip(-.3, .3), g.t); o.append("%d:%02d %+.0f(%.1f)" % (e // 60, e % 60, 1e4 * a[0], a[1]))
    print(f"reporter {lab:12s} n {int(m_.sum()):5d} d {w[m_].t.nunique():4d}", " ".join(o), flush=True)
w.to_parquet(D / "min_rep.parquet")
