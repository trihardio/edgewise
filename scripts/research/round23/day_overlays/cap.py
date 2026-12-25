"""Honest universe: how much of a single name is bearable? Caps on one name (the rest of its size is left out, not moved), buy-back stops, and the UGRO bar itself."""
import auc5; from auc5 import *
import pyarrow.parquet as pq
X = pd.read_parquet(D / "roll_dead.parquet"); days = ALL[ALL >= "2015"]; FL = 1000 / 37_000; PQ = H.parents[1] / "round22/review_ndx_stocks_in_play/data/p.parquet"
u = pq.read_table(PQ, columns=["sym", "d", "o", "h", "l", "c", "pc", "v", "adv", "atr", "raw", "gap"], filters=[("sym", "==", "UGRO"), ("d", ">=", pd.Timestamp("2026-03-18"))]).to_pandas(); print(u[u.d <= "2026-03-30"].round(3).to_string(index=False)); print("rows after", len(u[u.d > "2026-03-30"]), "last", u.d.max())
k = X[["d", "sym"]].drop_duplicates(); h = pq.read_table(PQ, columns=["sym", "d", "o", "h", "c"], filters=[("d", ">=", pd.Timestamp("2015-01-01")), ("adv", ">=", 5e7)]).to_pandas(); h["up"] = np.maximum(h.h, np.maximum(h.o, h.c)) / h.o - 1; h["d"] = h.d.astype("datetime64[us]"); X["d2"] = X.d.astype("datetime64[us]"); X = X.merge(h[["d", "sym", "up"]].rename(columns={"d": "d2"}), on=["d2", "sym"], how="left"); X["up"] = X.up.fillna(0); X = X[X.w >= FL]
def test(cap=9., stop=None, flt=None, slip=.03):
    A, B_ = [], []
    for i in range(5):
        x = X[X.src == f"own{i}"]; x = x[flt(x)] if flt else x; x = x.copy()
        if stop: q = (x.side < 0) & (x.up >= stop); x.loc[q, "e"] = stop + slip * (1 + stop) - x.sday[q]
        w = np.minimum(x.w.to_numpy(), cap); A.append(account(x, w, days, 37_000.).ret); B_.append(account(x, w, days, 37_000., 2.).ret)
    f = lambda q, s: np.mean([sh(r[s:]) for r in q]); y = np.mean([r.mean() * 25200 for r in A]); return dict(yr=y, sr=f(A, "2015"), sr2=f(B_, "2015"), sr22=f(A, "2022"), sr2_22=f(B_, "2022"), worst=100 * min(r.min() for r in A), dd=np.mean([100 * ((1 + r).cumprod() / (1 + r).cumprod().cummax() - 1).min() for r in A]), sr_noU=np.mean([sh(r[r.index != pd.Timestamp("2026-03-25")]) for r in A]))
T = {"as it is": test()} | {f"cap {c:.1%}": test(c) for c in (.03, .04, .05, .07)} | {f"stop {s:.0%}": test(stop=s) for s in (.2, .3, .5, 1.)} | {f"cap 4%, stop {s:.0%}": test(.04, s) for s in (.3, .5, 1.)} | {"price $10+": test(flt=lambda x: x.raw >= 10), "$100m+ a day": test(flt=lambda x: x.adv >= 1e8), "ATR under 15%": test(flt=lambda x: x.atr < .15), "ATR under 10%": test(flt=lambda x: x.atr < .10), "ATR under 10%, cap 4%": test(.04, flt=lambda x: x.atr < .10), "ATR under 15%, cap 4%": test(.04, flt=lambda x: x.atr < .15), "cap 4%, longs only": test(.04, flt=lambda x: x.side > 0), "cap 4%, shorts only": test(.04, flt=lambda x: x.side < 0)}
print(pd.DataFrame(T).T.round(2).to_string())
