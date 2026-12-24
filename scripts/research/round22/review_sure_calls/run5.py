"""Where my rebuild and the lab's file differ (its simulator on my prices, mine on its prices), the years before UVXY existed, and the size of the evidence."""
import sys; sys.dont_write_bytecode = True
from run2 import *
RS = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(RS / "round22/sure_calls")]
from s2f_cap import capped
q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["VIX", "VIX3M", "rf", "vx"]); q.index = pd.to_datetime(q.index); q = q[q.vx.notna()]
sg = signals(x); base, p, R, W = full(x); yy = x.index.year; name = lambda p_: {Y: "/".join(map(str, keys[k])) for Y, k in p_.items()}
lab = pd.read_csv(RS / "round22/sure_calls/returns_after_a_scare.csv", index_col=0, parse_dates=True).ret


def ch(R_, r_, idx):   # yearly choice with any calendar and bills
    y = idx.year; out = []; pk = {}
    for Y in range(2009, 2028):
        k = int(np.argmax(sharpe((R_ - r_[:, None])[y < Y][1:]))); pk[Y] = k; out.append(pd.Series(R_[y == Y, k], idx[y == Y]))
    return pd.concat(out)[:END], pk


print("lab panel", q.index[0].date(), q.index[-1].date(), "mine", x.index[0].date(), "| days only in one:", len(q.index.symmetric_difference(x.index)), [str(d.date()) for d in q.index.symmetric_difference(x.index)[:8]])
P = np.cumprod(1 + x.r.fillna(0).values)
L = np.array([capped(P, sg[s].fillna(False).values, h, x.rf.values, c) for s, h, c in keys]).T
a, pa = ch(L, x.rf.values, x.index); show("lab simulator, my data", a); print(years(a)); print("  picks", name(pa))
print("  gap to the lab's file, worst day", round((a - lab).abs().max(), 5))
ql = q.reindex(x.index); xl = x.assign(r=np.where(x.index <= "2011-10-04", np.maximum(1.5 * ql.vx, -.95) - .0095 / 252, x.r))
b, pb, *_ = full(xl); show("my simulator, lab's fund", b); print(years(b)); print("  picks", name(pb))
print("2009 alone, every pick: mine", {"/".join(map(str, keys[k])): round(100 * ((1 + R[yy == 2009, k]).prod() - 1), 1) for k in (pa[2009], p[2009])}, "| training Sharpe to 2008", {"/".join(map(str, keys[k])): round(float(sharpe((R[:, k] - x.rf.values)[yy < 2009][1:])), 2) for k in (pa[2009], p[2009])})
t8 = sharpe((R - x.rf.values[:, None])[yy < 2009][1:]); o = np.argsort(-t8)[:6]; print("top six at the end of 2008", [(name({0: k})[0], round(float(t8[k]), 2)) for k in o])
ex = np.log1p(base) - np.log1p(x.rf.reindex(base.index)); y = ex.index.year; print("gain over bills: before UVXY was listed", round(100 * ex[:"2011-10-04"].sum(), 1), "after", round(100 * ex["2011-10-05":].sum(), 1), "of which 2020 to 2023", round(100 * ex["2020":"2023"].sum(), 1))
x1 = load(1.0, .0089); c, pc, *_ = full(x1); show("1x note (VXX) before Oct 2011", c); print(years(c)); c.rename("ret").to_csv(D / "vxx_before_2011.csv", index_label="date")
mean = pd.Series(R.mean(1), x.index)["2009":END]; show("all 75 versions, equal parts", mean); print(years(mean))
f = np.random.default_rng(3); m = (base - x.rf.reindex(base.index)); mm = m.groupby(m.index.to_period("M")).sum().values
for nm, z in (("2009+", mm), ("2012+", mm[36:])):   # blocks of 12 months
    n = len(z); S = []
    for _ in range(4000):
        i = (f.integers(0, n, n // 12 + 1)[:, None] + np.arange(12)).ravel()[:n] % n; S.append(z[i].mean() * 1200)
    print(nm, "over bills a year", round(z.mean() * 1200, 2), "90% range from 12-month blocks", np.quantile(S, [.05, .95]).round(2))
for Y in (2020,):
    r_ = base.drop(base.index[base.index.year == Y]); print("without", Y, stats(r_, x), "2012+", stats(r_["2012":], x))
k = [i for i, z in enumerate(keys) if z[2] <= .3]; dd = {name({0: i})[0]: stats(pd.Series(R[:, i], x.index)[:END], x)["dd"] for i in k}; print("fall since July 2006 by version: median", np.median(list(dd.values())), "worst", max(dd.items(), key=lambda t: t[1]), "2027 pick", dd["V25T/252/0.05"])
