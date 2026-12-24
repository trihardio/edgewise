"""Last dates of the mission: dividend reinvestment, Russell reconstitution, Japan's record dates, and the metals around long auctions."""
import numpy as np, pandas as pd, cal, clock, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); r = cal.rets(C); I = C.index; F, B = cal.pos(I); mon = pd.Series(I.month, I); last = I[(B == -1).values]
def line(n, x, m, eras=(("2002", "2012"), ("2013", "2019"), ("2020", "2026"))):
    x = x.dropna(); m = m.reindex(x.index).fillna(False).astype(bool); s = cal.stat(x, m); o = f"{n:40s} n {s['n']:4d} ex {s['ex']:5.2f} t {s['t']:5.2f} |"
    for i, j in eras: k = cal.stat(x[i:j], m[i:j]) if len(x[i:j]) > 200 else {}; o += f" {k.get('ex', np.nan):5.2f} ({k.get('t', np.nan):4.1f})"
    print(o)
pay = last[last.month.isin([1, 4, 7, 10])]
for u, v in ((0, 0), (0, 1), (-2, 0), (1, 3)):
    for s in ("SPY", "QQQ"): line(f"SPY dividend paid {u}..{v} {s}", r[s], cal.around(I, pay, u, v))
rec = [f for y in range(1998, 2027) for f in I[(I.year == y) & (I.month == 6) & (I.weekday == 4) & (I.day >= 22) & (I.day <= 28)][-1:]]; x = r.IWM - r.SPY
for u, v in ((-10, 0), (-5, 0), (0, 0), (1, 5), (1, 10)): line(f"Russell day {u}..{v} IWM less SPY", x, cal.around(I, rec, u, v))
rd = last[last.month.isin([3, 9])]; y = r.EWJ - r.EFA
for u, v in ((-5, 0), (-3, -1), (1, 5)): line(f"Japan record date {u}..{v} EWJ less EFA", y, cal.around(I, rd, u, v))
au = clock.A[~clock.A.tips].d; E = (("2000", "2008"), ("2009", "2015"), ("2016", "2026"))
for s in [k for k in ("GC=F", "SLV", "HG=F", "PPLT", "GDX") if k in r]:
    for u, v in ((-3, 0), (1, 3), (1, 5)): line(f"long auction {u}..{v} {s}", r[s], cal.around(I, au, u, v), E)
w = (cal.around(I, au, -3, 0) * 1.) - (cal.around(I, au, 1, 3) & ~cal.around(I, au, -3, 0)) * 1.
for s in ("GLD", "SLV"): p = (w * r[s] - w.diff().abs() * .0005)["2005":].dropna(); print(s, "long before, short after: sharpe", [round(p[a:b].mean() / p[a:b].std() * 252 ** .5, 2) for a, b in (("2005", "2012"), ("2013", "2019"), ("2020", "2026"))])
