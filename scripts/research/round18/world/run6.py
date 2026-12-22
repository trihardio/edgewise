"""The survivors of families K and L as real trades with real holding and costs, design years only."""
import contextlib, io, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()):
    from run5 import L, d, sig, j
A = "2003-01-01"
rows, Y = [], {}
def book(nm, W, lag):
    """lag 1 = filled at the close that gives the signal; lag 2 = one close later"""
    y, y2 = L.pnl(d, W, lag=lag, start=A), L.pnl(d, W, 2, lag=lag, start=A)
    o, e = L.halves(y); h = W.shift(lag).fillna(0)[A:]
    side = np.sign(h.iloc[:, 0]); n = int(((side != side.shift()) & (side != 0)).sum())
    rows.append(dict(name=nm, lag=lag, sr_odd=o, sr_even=e, **L.stat(y), sr2x=L.stat(y2)["sr"], no10=L.stat(y.drop(y.nlargest(10).index))["sr"],
                     trades=n, bp_trade=1e4 * y.sum() / n)); Y[nm + f" lag{lag}"] = y
s = sig["calendar"].reindex(d.days)
k = pd.DataFrame({"SPY": -np.sign(s).fillna(0)})
at = pd.Series(range(len(d.days)), d.days)
a = pd.DatetimeIndex(sorted(set(j[j["original_security_term"].str.startswith(("30-Year", "29-Year"))]["auction_date"]))).intersection(d.days)
b, c = np.zeros(len(at)), np.zeros(len(at))
for i in at[a]:
    b[max(i - 5, 0):i] = -1; c[i:i + 5] = 1      # weight at close t earns t+1, auction dates are published days ahead
T = lambda v: pd.DataFrame({"TLT": v}, d.days)
book("K calendar SPY", k, 1); book("K calendar SPY", k, 2)
book("K calendar SPY-TLT", k.assign(TLT=-k["SPY"]), 1)
book("L TLT short before", T(b), 1); book("L TLT long after", T(c), 1); book("L TLT short before, long after", T(b + c), 1)
t = pd.DataFrame(rows); t.to_csv(L.HERE / "versions_kl_books.csv", index=False)
print(t.round(2).to_string(index=False))
for n in ("K calendar SPY lag1", "L TLT short before lag1", "L TLT short before, long after lag1"):
    print(n, {int(q): round(100 * v, 1) for q, v in Y[n].groupby(Y[n].index.year).sum().items()})
gap = (pd.to_datetime(j["auction_date"]) - pd.to_datetime(j["announcemt_date"])).dt.days
print("calendar days from announcement to a 30-year auction: min", gap[j["original_security_term"].str.startswith(("30-Year", "29-Year"))].min(), "median", gap[j["original_security_term"].str.startswith(("30-Year", "29-Year"))].median())
