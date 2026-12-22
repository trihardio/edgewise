"""Dividends by yield around the ex-date (total return, 10% tax), Lebaran and window dressing on the IHSG."""
import ix, numpy as np, pandas as pd
def div(m, tag, lo, hi):
    D = m["C"].index; d = pd.read_parquet(ix.ROOT / "scripts/research/round14/w1_idx_bear/cache/divs.parquet", columns=["day", "sym", "dividend", "close_raw"]); d = d[(d.dividend > 0) & (d.day >= D[30]) & (d.day <= D[-1])]; d["code"] = d.sym.str.replace("IDX:", ""); d["y"] = d.dividend / d.close_raw; d["i"] = D.searchsorted(d.day)
    print(tag, len(d))
    for a, b in ((.0, .02), (.02, .05), (.05, .1), (.1, .4)):
        z = d[(d.y > a) & (d.y <= b)]
        for off in (-21, -11, -6, -1, 0, 5): ix.show(f"  yield {a:.0%}-{b:.0%} buy after ex{off:+d}", ix.study(m, pd.DataFrame(dict(code=z.code, t=D[(z.i + off).clip(0, len(D) - 1)] + pd.Timedelta(hours=18))), ks=(5, 10, 20, 40), minval=1e9), (5, 10, 20, 40))
div(ix.load(), "2020-26", 0, 0)
P = pd.read_parquet(ix.H / "data/idx_daily.parquet")["ID"].dropna(); P = P[P.shift(1) != P]; i = P.index
eid = pd.to_datetime("1995-03-03 1996-02-20 1997-02-09 1998-01-30 1999-01-19 2000-01-08 2000-12-27 2001-12-16 2002-12-06 2003-11-25 2004-11-14 2005-11-03 2006-10-24 2007-10-13 2008-10-01 2009-09-20 2010-09-10 2011-08-31 2012-08-19 2013-08-08 2014-07-28 2015-07-17 2016-07-06 2017-06-25 2018-06-15 2019-06-05 2020-05-24 2021-05-13 2022-05-02 2023-04-22 2024-04-10 2025-03-31 2026-03-20".split())
def win(a, b, base): return pd.Series({y: P.iloc[min(k + b, len(P) - 1)] / P.iloc[k + a] - 1 for y, k in base.items()})
k = {str(e)[:4] + ("b" if str(e)[:7] == "2000-12" else ""): i.searchsorted(e, "left") - 1 for e in eid}                 # last session before Eid
for a, b in ((-20, 0), (-10, 0), (-5, 0), (0, 1), (0, 5), (0, 20), (-10, 5)): w = win(a, b, k); print(f"Eid window {a:+d}..{b:+d}: mean {w.mean()*100:+.2f}% median {w.median()*100:+.2f}% win {(w>0).mean()*100:.0f}% t{w.mean()/w.std()*len(w)**.5:.1f} since 2010 {w[w.index>='2010'].mean()*100:+.2f}%")
ye = {y: i.searchsorted(pd.Timestamp(f"{y}-12-31"), "right") - 1 for y in range(1991, 2026)}
for a, b in ((-20, 0), (-10, 0), (-5, 0), (0, 5), (0, 20)): w = win(a, b, ye); print(f"Year-end {a:+d}..{b:+d}: mean {w.mean()*100:+.2f}% win {(w>0).mean()*100:.0f}% t{w.mean()/w.std()*len(w)**.5:.1f} since 2010 {w[w.index>=2010].mean()*100:+.2f}% win {(w[w.index>=2010]>0).mean()*100:.0f}% last6 {(w.tail(6)*100).round(1).tolist()}")
r = P.pct_change(20); print("any 20 sessions: mean %.2f%% win %.0f%%; since 2010 %.2f%%" % (r.mean() * 100, (r > 0).mean() * 100, r[r.index >= "2010"].mean() * 100))
