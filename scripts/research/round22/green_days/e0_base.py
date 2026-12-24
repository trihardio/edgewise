"""Round 21's three accounts, single books, cash and indexes: how green were they? Then: which books pay on the days the others lose?"""
from lib import *
P21 = H.parents[1] / "round21/review_portfolio"
rows = {}
for a in ("steady", "aggressive", "moonshot"):
    d = pd.read_csv(P21 / f"returns_{a}_corrected.csv", parse_dates=[0], index_col=0).iloc[:, 0]; d.index = pd.DatetimeIndex(d.index).as_unit("ns"); rows["r21 " + a + " 1x"] = green(d["2022":"2026-11-30"])
print(pd.DataFrame(rows).T.round(1).to_string())
# who pays on red days: every book at 10% volatility a year, against the equal-risk mix of all books that are not the same bet (weekly correlation under 0.5) and not itself
r = R2["2022":"2026-11-30"].drop(columns=[b for b in BAD if b in R2]); z = r / (r.std() * 365 ** .5) * .1; C = r.resample("W").sum(min_count=1).corr(min_periods=26); out = []
for b in z:
    o = [n for n in z if n != b and not C.loc[b, n] > .5]; pl = PL[o]; mix = pd.concat([z[[n for n in o if pl[n] == p]].mean(axis=1) for p in ("cr", "id", "us")], axis=1).mean(axis=1); q = pd.concat([z[b], mix], axis=1, keys=["b", "m"]).dropna(); red = q.m < 0; bad = q.m <= q.m.quantile(.1); w = q.resample("W").sum(); wr = w.m < 0; act = q.b != 0
    out.append(dict(book=b, place=PL[b], days=len(q), mean_bp=1e4 * q.b.mean(), red_bp=1e4 * q.b[red].mean(), t_red=q.b[red].mean() / q.b[red].std() * red.sum() ** .5, worst10_bp=1e4 * q.b[bad].mean(), t_bad=q.b[bad].mean() / q.b[bad].std() * bad.sum() ** .5, green_on_red=100 * (q.b[red & act] > 0).mean(), wk_red_bp=1e4 * w.b[wr].mean(), corr=q.b.corr(q.m), wcorr=w.b.corr(w.m)))
t = pd.DataFrame(out).set_index("book").sort_values("red_bp", ascending=False); t.to_csv(H / "red_days.csv", float_format="%.2f"); print(t.round(2).head(28).to_string())
