"""A stop 17 times the price away is no stop for a person. The hand-made clean score in the pick book: short stops capped, or wild coins left out."""
import f1_book as f
from f1_book import *

sc = np.load(H / "data/flowmix_score_clean.npy")
KW = dict(stop=.98, target=.95, size="range")
show = lambda n, r: print(f"{n:42s}", st(r["2022":]), flush=True)
show("as is", run(sc=sc, **KW)[0])
lv = level
for cap in (2., 1., .6, .3):
    f.level = lambda d, i, s, kind, q, h=7, cap=cap: np.minimum(lv(d, i, s, kind, q, h), cap) if (s < 0 and kind == "stop") else lv(d, i, s, kind, q, h)
    show(f"short stops at most {cap:.0%} away", run(sc=sc, **KW)[0])
f.level = lv
D, I = np.meshgrid(np.arange(len(days))[days >= "2021-02-01"], np.arange(len(coins)), indexing="ij")
W = np.zeros(sc.shape)
W[days >= "2021-02-01"] = level(D.ravel(), I.ravel(), -1, "stop", .98).reshape(D.shape)
for cut in (1., 2.):
    show(f"no shorts whose stop is over {cut:.0%} away", run(sc=np.where((W > cut) & (sc < .5), .5, sc), **KW)[0])
q = (sc <= .06) & (days >= "2022")[:, None]
print("A and B shorts whose level is over 100% away:", round(100 * float((W[q] > 1).mean()), 1), "%, over 200%:", round(100 * float((W[q] > 2).mean()), 1), "%")
