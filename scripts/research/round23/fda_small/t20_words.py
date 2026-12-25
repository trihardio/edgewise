"""Any 8-K with approval wording ("FDA approves", "FDA approval of", "FDA has approved" ...) from a small drug company, not an earnings release, first in 63 sessions; without the approvals of appr_book."""
from appr_book import *
from t3_miss import hits
q = hits("appr2"); q["since"] = q.k - q.groupby("j").k.shift(1); e = study(q[["j", "k", "sess", "since", "er", "press", "items"]], (1, 3, 5, 10, 21, 42, 60)); e.to_parquet(W / "e_words.parquet"); u = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & ~e.er & ~(e.since <= 63)].copy(); hs = (1, 5, 10, 21, 60); a = appr(); s = set((j, k + i) for j, k in zip(a.j, a.k) for i in range(-3, 6)); u["known"] = [(j, k) in s for j, k in zip(u.j, u.k)]
line(u, "all wording", hs); line(u[u.known], "first approvals of the book", hs); o = u[~u.known]; line(o, "the rest", hs); news = o["items"].str.contains("8.01|7.01") & ~o["items"].str.contains("1.01|3.02|5.02|5.07"); line(o[news], "  news only", hs)
for lo, hi in ((-9, -.05), (-.05, .02), (.02, .08), (.08, .3), (.3, 9)): line(o[news & (o.gap > lo) & (o.gap <= hi)], f"  news, gap {lo}..{hi}", hs)
for lo, hi in ((2e7, 3e8), (3e8, 2e9)): line(o[news & (o.mc >= lo) & (o.mc < hi)], f"  news, cap {lo/1e6:.0f}-{hi/1e6:.0f}m", hs)
line(o[news & (o.y <= 2018)], "  news to 2018", hs); line(o[news & (o.y > 2018)], "  news 2019 on", hs)
