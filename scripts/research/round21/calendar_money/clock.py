"""Auction clock: short the long Treasury fund into the 10, 20 and 30-year auctions, long after them and into the month end. Rolling book, 2008-2026."""
import re, itertools, numpy as np, pandas as pd, cal, book, warnings; warnings.filterwarnings("ignore")
from book import I, r, ro, bill, net, st, sh, F, B, last_ok
def auctions():
    a = pd.read_parquet(cal.D / "auctions.parquet")[["auction_date", "announcemt_date", "security_term", "inflation_index_security"]]; a.columns = ["d", "n", "term", "tips"]; a["tips"] = a.tips.eq("Yes")
    x = open(cal.D / "tentative_2026-11.xml", encoding="utf-8").read(); g = lambda k, s: (re.findall(f"<{k}>(.*?)</{k}>", s) or [""])[0]
    t = [dict(d=g("AuctionDate", s), n=g("AnnouncementDate", s), term=g("SecurityTermWeekYear", s), tips=g("TIPS", s) == "Y") for s in re.findall(r"<AuctionCalendarDate>(.*?)</AuctionCalendarDate>", x, re.S)]; t = pd.DataFrame(t)
    a["d"] = pd.to_datetime(a.d); a["n"] = pd.to_datetime(a.n, errors="coerce"); t["d"] = pd.to_datetime(t.d); t["n"] = pd.to_datetime(t.n)
    a = pd.concat([a[["d", "n", "term", "tips"]], t[t.d > a.d.max()]]); return a[a.term.str.contains(r"^(?:9|10|19|20|29|30)-Y", regex=True)].sort_values("d").reset_index(drop=True)
A = auctions()
def pre(u, tips):
    """short from u sessions before the auction to its day, never before the first close after the announcement"""
    m = pd.Series(False, I); a = A if tips else A[~A.tips]
    for d, n in zip(a.d, a.n): 
        j = I.searchsorted(d)
        if j >= len(I) or I[j] != d: continue
        lo = max(j - u, I.searchsorted(n) + 1 if pd.notna(n) else 0, 0); m.iloc[lo:j + 1] = True
    return m
def post(v, tips): return cal.around(I, (A if tips else A[~A.tips]).d[lambda s: s.isin(I)], 1, v) if v else pd.Series(False, I)
ref = pd.Series(I.month.isin([2, 5, 8, 11]), I)
def pos(u, v, k, onlyref, tips):
    w = pd.Series(0., I); w[post(v, tips)] = 1.
    if k: w[(B >= -k) & last_ok & (ref if onlyref else True)] = 1.
    w[pre(u, tips)] = -1.; return w.to_frame("TLT")
GRID = {(u, v, k, o, t): pos(u, v, k, o, t) for u in (2, 3, 4, 5) for v in (0, 3, 5) for k in (0, 3, 5, 7, 10) for o in ((False, True) if k else (False,)) for t in (False, True)}
if __name__ == "__main__":
    print(len(GRID), "versions; auctions a year", A[A.d >= "2003"].assign(y=lambda z: z.d.dt.year).groupby(["y", "tips"]).size().unstack().fillna(0).astype(int).T.to_string())
    for p in (1, 5, 20, len(GRID)):
        c, w, log = book.chain(GRID, r, 2008, pick=p); print(f"\nbest {p}: {st(c)}"); c2, _, _ = book.chain(GRID, r, 2008, fee=2, pick=p); co, _, _ = book.chain(GRID, ro, 2008, pick=p); print("   2x costs", st(c2, 0), "\n   open fills", st(co, 0), f"| turns a year {w.TLT.diff().abs().sum() / 19:.0f} gross {w.abs().mean().iloc[0]:.0%}")
        if p == 1: print("   ", [f"{str(y)[2:]}:{k[0]}" for y, k in log.items()][::3])
        w.to_parquet(cal.D / f"clock{p}.parquet")
    for n, k in (("short into auctions only, 3", (3, 0, 0, False, False)), ("month end 7 refunding only", None)):
        w = GRID[k] if k else ((B >= -7) & last_ok & ref).astype(float).to_frame("TLT"); print(n, st(net(w, r)["2008":]))
