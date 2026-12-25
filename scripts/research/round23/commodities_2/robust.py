"""How much of the small-contract result hangs on book size, trading band and fill day?"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from micro2 import *
v = scale(q[SMALL].reindex(columns=q.columns).fillna(0), r, cost); f11 = fee
def whole2(K, band=.6, lag=2, k=1.):
    want = (v[SMALL] * K / N[SMALL]).to_numpy(); cur = np.zeros(len(SMALL)); have = np.zeros_like(want)
    for t in range(len(want)): x = np.nan_to_num(want[t]); cur = np.where(np.abs(x - cur) >= band, np.round(x), cur); have[t] = cur
    p = pd.DataFrame(have, v.index, SMALL).shift(lag).fillna(0); return ((p * N[SMALL] * r[SMALL].fillna(0)).sum(axis=1) - k * (p.diff().abs().fillna(0) * f11[SMALL]).sum(axis=1) - k * (p.abs() * f11[SMALL] * 2 * m.ryr[SMALL] / 252).sum(axis=1)) / K, p
o = pd.DataFrame({(K, b): {w_: sr(whole2(K, b)[0][a_:b_]) for w_, (a_, b_) in dict(all=("2005", "2026"), old=("2005", "2017"), mid=("2018", "2024-03"), new=("2024-04", "2026")).items()} for K in range(30000, 65000, 5000) for b in (.5, .6, .75, 1.)}).T
print("28 runs, book 30 to 60 thousand, four bands: mean", o.mean().round(2).to_dict(), "worst", o.min().round(2).to_dict(), "best", o.max().round(2).to_dict())
for i, row_ in o.iterrows(): log("robust", f"book {i[0]} band {i[1]}", whole2(*i)[0]["2005":], whole2(*i, k=2.)[0]["2005":])
print("filled 1, 5, 20 days later:", [round(sr(whole2(40000, .6, l)[0]["2005":]), 2) for l in (3, 7, 22)], "| costs x2, x3, x5:", [round(sr(whole2(40000, k=c)[0]["2005":]), 2) for c in (2, 3, 5)])
y, p = whole2(40000); print("gross mean", round(float((p.abs() * N[SMALL]).sum(axis=1)["2005":].mean() / 4e4), 2), "max", round(float((p.abs() * N[SMALL]).sum(axis=1)["2005":].max() / 4e4), 2), "trades a year", round(float(p.diff().abs().sum(axis=1)["2005":].mean() * 252), 0), "fees a year %", round(float((p.diff().abs() * f11[SMALL]).sum(axis=1)["2005":].mean() * 25200 / 4e4), 2))
g_ = ((p * N[SMALL] * r[SMALL].fillna(0)) / 4e4)["2005":].mean() * 25200; print("gain by good, % a year", g_.round(1).to_dict(), "without the best three", round(sr((((p * N[SMALL] * r[SMALL].fillna(0)) / 4e4)["2005":].drop(columns=g_.nlargest(3).index)).sum(axis=1)), 2))
ch_ = (p != p.shift(1)); print("position spells (independent trades) since 2005:", int(((np.sign(p) != np.sign(p.shift(1))) & (p != 0))["2005":].sum().sum()))
tr = []                                                       # one trade: a good held on one side, in units of its own month's swing at entry
for c in SMALL:
    s_ = np.sign(p[c]["2005":]); gid = (s_ != s_.shift()).cumsum(); vv = vol(r)[c] / np.sqrt(12)
    for _, z_ in s_.groupby(gid):
        if z_.iloc[0] != 0: tr.append(((z_ * r[c].reindex(z_.index).fillna(0)).sum() - .001) / vv[z_.index[0]])
tr = np.array(tr); print("trades", len(tr), "won", round(100 * (tr > 0).mean(), 1), "% average in monthly swings", round(tr.mean(), 2), "last positions", p.iloc[-1][p.iloc[-1] != 0].to_dict())
