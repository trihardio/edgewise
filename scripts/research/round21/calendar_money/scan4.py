"""What else moves on Treasury money days: settlement days (cash leaves the banks), corporate tax days, and other markets around the long auctions."""
import numpy as np, pandas as pd, cal, clock, book, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); r = cal.rets(C); I = C.index; a = pd.read_parquet(cal.D / "auctions.parquet"); a["i"] = pd.to_datetime(a.issue_date); a["amt"] = pd.to_numeric(a.offering_amt, errors="coerce"); iss = a.groupby("i").amt.sum(); iss = iss[iss.index >= "2002"]
def line(n, x, m):
    x = x.dropna(); m = m.reindex(x.index).fillna(False).astype(bool); s = cal.stat(x["2002":], m["2002":]); o = f"{n:30s} n {s['n']:4d} ex {s['ex']:5.2f} t {s['t']:5.2f} |"
    for i, j in (("2002", "2012"), ("2013", "2019"), ("2020", "2026")): k = cal.stat(x[i:j], m[i:j]) if len(x[i:j]) > 200 else {}; o += f" {k.get('ex', np.nan):5.2f} ({k.get('t', np.nan):4.1f})"
    print(o)
big = iss.index; tax = [d for y in range(2002, 2027) for d in (f"{y}-04-15", f"{y}-06-15", f"{y}-09-15", f"{y}-12-15")]; tax = I[np.clip(I.searchsorted(pd.to_datetime(tax)), 0, len(I) - 1)]
for u, v in ((0, 0), (-1, 0), (1, 2), (0, 2)):
    for s in ("SPY", "HYG", "QQQ"): line(f"coupon settlement {u}..{v} {s}", r[s], cal.around(I, big, u, v))
for u, v in ((-3, 0), (0, 3), (1, 5), (-5, -1)):
    for s in ("SPY", "TLT", "EEM"): line(f"corporate tax day {u}..{v} {s}", r[s], cal.around(I, tax, u, v))
au = clock.A[~clock.A.tips].d
for s in ("SPY", "GLD", "FXY", "XLU", "LQD", "IEF", "TIP", "HYG", "SLV", "EWZ", "FXE"):
    for u, v in ((-3, 0), (1, 3)): line(f"long auction {u}..{v} {s}", r[s], cal.around(I, au, u, v))
t = clock.A[clock.A.tips].d; b = a[a.security_term.str.match(r"(2|5|7)-Year") & a.inflation_index_security.ne("Yes")]; b = pd.to_datetime(b.auction_date).unique()
for n, d in (("TIPS 10/30y", t), ("2/5/7y", b)):
    for u, v in ((-3, 0), (1, 3)):
        for s in ("TLT", "IEF"): line(f"{n} {u}..{v} {s}", r[s], cal.around(I, d, u, v))
print("\nclock with other sleeves beside it (2010-26, 1x)"); from book import net, st, bill
cl = pd.read_parquet(cal.D / "clock20.parquet").reindex(book.I).fillna(0); q = pd.read_parquet(cal.D / "qw10.parquet").reindex(book.I).fillna(0); rr = book.r
print("quarter funds alone, held against SPY: corr", round(net(q, rr)["2010":].corr(rr.SPY["2010":]), 2), "average weight", round(q["2010":].sum(axis=1).mean(), 2))
for w0 in (.25, .3, .5): u = cl.copy(); u["SPY"] = w0; u = u.div(u.abs().sum(axis=1).clip(lower=1), axis=0); print(f"clock + SPY {w0} all the time", st(net(u, rr)["2010":], 0))
u = cl.copy(); u["SPY"] = cal.start(book.I, "Q", 1, 15) * 1.; u = u.div(u.abs().sum(axis=1).clip(lower=1), axis=0); print("clock + SPY first 15 sessions of a quarter", st(net(u, rr)["2010":], 0))
