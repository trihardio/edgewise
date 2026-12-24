"""CALM BUT NOT ASLEEP: short VIX futures when VIX is below its own middle but stock correlation is not low. Family fixed first, choice each January from earlier years only.
Correlation from the 9 sector SPDRs (Yahoo, known at the close, unlike the French industry file) and Cboe implied correlation. Traded at the NEXT day's settlement."""
import itertools, sys
from panel import *
P = pd.read_parquet(H / "data/panel.parquet"); ex = (P.spx - P.rf); Z = .3
def rank(x, n): return x.rolling(n, n // 2).rank(pct=True)
def sector_corr(n):
    q = pd.read_parquet(H / "data/px.parquet"); q = q[q.t.isin("XLK XLF XLE XLV XLI XLP XLU XLB XLY".split())]; q = q.assign(d=q.Dividends.fillna(0)); px = q.pivot(columns="t", values="Close"); R = ((px + q.pivot(columns="t", values="d")) / px.shift(1) - 1).reindex(P.index); c = R.rolling(n).corr(); k = 9
    s = c.groupby(level=0).sum(min_count=9).sum(axis=1, min_count=9); return ((s - k) / (k * (k - 1))).reindex(P.index) * 100
P["SC21"], P["SC63"] = sector_corr(21), sector_corr(63); C = ("SC21", "SC63", "COR1M", "COR3M")
def rk(x, w): return (rank(x, 252) + rank(x, 126)) / 2 if w == "mix" else rank(x, w)
WIN = (126, 252, 504, "mix"); RV = {w: rk(P.VIX, w) for w in WIN}; RC = {(c, w): rk(P[c], w) for c in C for w in WIN}
for w in WIN: RC[("mean4", w)] = sum(RC[(c, w)] for c in C) / 4
def want(k):
    w, c, vt, ct, third = k; g = (RV[w] < vt) & (RC[(c, w)] > ct); return (g & (P.VIX < P.f1 * .97) if third else g).astype(float)
FAM = list(itertools.product(WIN, C + ("mean4",), (.4, .5, .6), (.2, .3, .4, .5), (0, 1)))
def pnl(w, size=Z, cm=1.0, vx=None):
    """w: gate known at close t; futures sold at the settlement of t+1."""
    h = w.shift(1).fillna(0) * size; y = (P.vx if vx is None else vx).fillna(0)
    return -h.shift(1).fillna(0) * y - cm * (h.diff().abs().fillna(0) * .001 + h * .0001)
def sr(x): return float(x.mean() / x.std() * 252 ** .5) if x.std() > 0 else np.nan
def chain(X, first=2010, how=.1):
    o, pk = [], {}
    for y in range(first, 2027):
        p = X.loc[:str(y - 1)]; q = (p.mean() / p.std()).where((p != 0).sum() > 60).sort_values(ascending=False); n = 1 if how == 1 else max(1, int(len(q) * how)); pk[y] = list(q.index[:n]); o.append(X[pk[y]].loc[str(y)].mean(axis=1))
    return pd.concat(o), pk
def show(n, x):
    yr = {int(a): round(float((1 + b).prod() - 1) * 100, 1) for a, b in x.groupby(x.index.year)}; best = max(yr, key=yr.get); xb = x[x.index.year != best]; s = ex.reindex(x.index)
    print(f"{n:26s} Sharpe {sr(x):.2f} (2019+ {sr(x['2019':]):.2f}) excess %/yr {x.mean()*25200:.1f} vol {x.std()*1587:.1f} dd {st(x)['dd']} worst {x.min()*100:.1f} | no best year {xb.mean()*25200:.1f} | corr S&P {x.corr(s):.2f}\n   {yr}")
if __name__ == "__main__":
    V = {k: want(k) for k in FAM}; X = pd.DataFrame({k: pnl(w) for k, w in V.items()}).loc["2006-09":]; X2 = pd.DataFrame({k: pnl(w, cm=2) for k, w in V.items()}).loc["2006-09":]
    T = pd.DataFrame({k: [sr(X[k].loc[a:b]) for a, b in (("2006", "2012"), ("2013", "2018"), ("2019", "2026"))] for k in X}).T; print("family", len(T), "share above zero by era", (T > 0).mean().round(2).tolist(), "median", T.median().round(2).tolist())
    lev = T.groupby(level=[1]).median().round(2); print("by correlation measure\n", lev.to_string()); print("by window", T.groupby(level=0).median().round(2).to_dict("index")); print("by corr floor", T.groupby(level=3).median().round(2).to_dict("index")); print("by third key", T.groupby(level=4).median().round(2).to_dict("index"))
    base = {k: pnl((RV[k] < .5).astype(float)) for k in WIN}; print("one key only (VIX rank < .5, no correlation key):", {k: [round(sr(b.loc[a:c]), 2) for a, c in (("2006", "2012"), ("2013", "2018"), ("2019", "2026"))] for k, b in base.items()})
    opp = {k: pnl(((RV["mix"] < .5) & (RC[("mean4", "mix")] <= .3)).astype(float)) for k in ("low",)}["low"]; print("VIX low AND correlation asleep:", [round(sr(opp.loc[a:c]), 2) for a, c in (("2006", "2012"), ("2013", "2018"), ("2019", "2026"))])
    for how in (1, .02, .1, .3, 1.01):
        r, pk = chain(X, how=how); show(f"roll, share {how}", r)
        if how == .1: r.rename("ret").to_csv(H / "data/calm_roll.csv"); R2, _ = chain(X2, how=how); show("  2x costs", R2); print({y: v[0] for y, v in pk.items() if y % 4 == 2})
    T.reset_index().astype(str).assign(step="calm").to_csv(H / "data/trials_calm.csv", index=False)
