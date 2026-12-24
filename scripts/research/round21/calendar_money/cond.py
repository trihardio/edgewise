import numpy as np, pandas as pd, cal, bonds, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); r = cal.rets(C); I = C.index; F, B = cal.pos(I); mo = pd.Series(I.month, I); M = I.to_period("M")
us30 = bonds.ret(bonds.Y["US 30y"], 30).reindex(I); X = {"US30 90-02": us30["1990":"2002-07"], "TLT 02-12": r.TLT["2002-08":"2012"], "TLT 13-19": r.TLT["2013":"2019"], "TLT 20-26": r.TLT["2020":], "TLT all": r.TLT["2002-08":]}
def show(n, m):
    o = f"{n:34s}"
    for k, x in X.items():
        x = x.dropna(); a = cal.stat(x, m.reindex(x.index).fillna(False).astype(bool)); o += f" {a['ex']:5.2f} ({a['t']:4.1f},{a['n']:3d})"
    print(o)
print(" " * 34, list(X)); E7, E5, E3 = (B >= -7), (B >= -5), (B >= -3); f7 = F <= 7
sp = r["^GSPC"].groupby(M).cumsum(); ups = sp.where(B == -8).groupby(M).transform("max"); b30 = us30.fillna(r.TLT).groupby(M).cumsum(); upb = b30.where(B == -8).groupby(M).transform("max"); vol = r.TLT.fillna(us30).rolling(20).std().shift(1); hv = vol > vol.rolling(750, min_periods=250).median()
for n, m in (("last7", E7), ("first7", f7)):
    show(n, m); show(n + " refunding month (2,5,8,11)", m & mo.isin([2, 5, 8, 11])); show(n + " quarter end month", m & mo.isin([3, 6, 9, 12])); show(n + " quarter first month", m & mo.isin([1, 4, 7, 10])); show(n + " stocks up this month", m & (ups > 0)); show(n + " stocks down", m & (ups <= 0)); show(n + " bonds up this month", m & (upb > 0)); show(n + " bonds down", m & (upb <= 0)); show(n + " high vol", m & hv); show(n + " low vol", m & ~hv)
au = pd.read_parquet(cal.D / "auctions.parquet"); au["d"] = pd.to_datetime(au.auction_date); A = au[au.security_term.str.match(r"(10|9|30|29|20|19)-Year")].groupby(lambda i: au.d[i]).size().index; A3 = cal.around(I, A, -3, 0); A5 = cal.around(I, A, -5, 0); P5 = cal.around(I, A, 1, 5)
show("3 before long auction", A3); show("  of these, session over 7", A3 & (F > 7)); show("first7 not before auction", f7 & ~A5); show("first7 and before auction", f7 & A5); show("after auction, not last7", P5 & ~A3 & ~E7); show("last7 not auction window", E7 & ~A3)
show("middle rest", (F > 7) & (B < -7) & ~A5)
wd = pd.Series(I.weekday, I)
for d in range(5): show(f"weekday {d} in last7", E7 & (wd == d))
