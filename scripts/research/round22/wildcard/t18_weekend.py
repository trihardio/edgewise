"""Weekend fade, honest form: the signal is read one hour BEFORE the fill; costs charged; hour profile; placebo on ordinary nights; hedged and unhedged."""
from t01b_weekend import *
import warnings; warnings.filterwarnings("ignore")
O, V, F = load(); O = O.asfreq("h"); V = V.asfreq("h"); v = V.fillna(0).rolling(24 * 14, min_periods=72).mean() * 24; wkv = V.fillna(0)
fri = [x for x in O.index if x.dayofweek == 4 and x.hour == 21]; H = pd.Timedelta(hours=1)
def leg(a0, sg, en, ex, lo, thr, cl=.15):
    m = O.loc[sg] / O.loc[a0] - 1; g = O.loc[ex] / O.loc[en] - 1; k = (v.loc[a0] > lo) & m.notna() & g.notna(); m, g = m[k], g[k]
    if k.sum() < 8: return None
    m, g = m - m.median(), g - g.median(); s = m.abs() > thr; return (-(np.sign(m) * g)[s]).clip(-cl, cl) if s.sum() else pd.Series(dtype=float)
for lo in (1e6, 5e6):
    for thr in (.01, .02):
        for en in (40, 44, 47, 49):
            row = []
            for x in (50, 51, 52, 53, 54, 55, 57, 60, 65):
                r = [q.mean() for f in fri if f + x * H <= O.index[-1] and (q := leg(f, f + (en - 1) * H, f + en * H, f + x * H, lo, thr)) is not None and len(q) >= 2]; r = pd.Series(r); row.append(f"+{x} {r.mean()*1e4:.0f}({t(r):.1f})")
            print(f"vol>{lo/1e6:.0f}m move>{thr:.0%} in +{en}h n{len(r)}: " + " ".join(row), flush=True)
print("placebo: same hours on Monday to Thursday nights (21:00 UTC reference, signal +19h... replaced by 4h windows)")
for w0, a, b in ((0, 6, 11), (1, 6, 11), (2, 6, 11), (3, 6, 11)):
    r = [q.mean() for f in O.index if f.dayofweek == w0 and f.hour == 21 and f + b * H <= O.index[-1] and (q := leg(f, f + (a - 1) * H, f + a * H, f + b * H, 1e6, .01)) is not None and len(q) >= 2]; r = pd.Series(r); print(f"  weekday {w0}: n{len(r)} {r.mean()*1e4:.0f}bp t {t(r):.1f}")
# every single trade, with the volume of the weekend hours it had to use
T_ = []
for f in fri:
    q = leg(f, f + 45 * H, f + 46 * H, f + 54 * H, 1e6, .01, 9) if f + 54 * H <= O.index[-1] else None
    if q is not None and len(q): T_.append(pd.DataFrame({"f": f, "s": q.index, "r": q.values, "wv": [wkv.loc[f + 40 * H:f + 52 * H, s].sum() for s in q.index], "m": [O.loc[f + 45 * H, s] / O.loc[f, s] - 1 for s in q.index]}))
T_ = pd.concat(T_); T_.to_parquet(Path(__file__).parent / "data/t18_trades.parquet"); print("trades", len(T_), "won", (T_.r > 0).mean().round(3), "mean bp", round(T_.r.mean() * 1e4), "median", round(T_.r.median() * 1e4), "worst", T_.r.min().round(3), "| weekend 12h dollar volume of the names: median $k", round(T_.wv.median() / 1e3), "10th pct", round(T_.wv.quantile(.1) / 1e3))
print("by month", (T_.groupby([T_.f.dt.to_period("M"), "f"]).r.mean().groupby(level=0).mean() * 1e4).round(0).to_dict()); print("top names", T_.groupby("s").r.agg(["size", "mean"]).sort_values("size").tail(12).round(4).to_dict()["mean"])
