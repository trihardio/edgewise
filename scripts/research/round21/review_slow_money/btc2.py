"""How much hangs on where the bitcoin history starts, and on the assumed length of the live cycle."""
import btc; from btc import *
R0 = btc.r.copy(); C0 = btc.cash.copy(); lab = pd.read_csv(LAB / "returns_btc_cycle.csv", index_col=0, parse_dates=True).ret
def st(x): y = len(x) / 365.25; z = x - C0.reindex(x.index); return dict(cagr=round(float((1 + x).prod() ** (1 / y) - 1) * 100, 1), sharpe=round(float(z.mean() / z.std() * 365 ** .5), 2), dd=round(float(dd(x)) * 100, 1))
print("hold", st(R0[(R0.index > H[1]) & (R0.index <= END)]))
for s in ("2010-07-19", "2010-10-01", "2011-01-01", "2011-03-01", "2011-06-01", "2011-07-01", "2011-09-01", "2012-01-01", "2012-06-01", "2012-11-28"):
    btc.r = R0[s:]; btc.cash = C0[s:]
    for n in (5, 10):
        o, pk, _ = run(pre=True, n=n); g = [round((1 + o[(o.index > H[i]) & (o.index <= H[i + 1])]).prod(), 1) for i in (1, 2, 3)]
        print(s, n, st(o), "x per cycle", g, "first windows", pk["2016-07-09"][:5] if n == 5 else "", "| corr lab", round(o.corr(lab), 3))
        if s == "2010-07-19" and n == 5: o.rename("ret").rename_axis("date").to_csv(ME / "data/btc_allhistory.csv"); print("   ", years(o))
btc.r, btc.cash = R0, C0
for last in ("2028-01-15", "2028-07-15"): H[4] = pd.Timestamp(last); print("next halving", last, st(run()[0]))
