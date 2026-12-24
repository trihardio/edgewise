"""A list of what not to hold: the 10 or 20 members at the bottom of each ranking, against the average member and against QQQ; and a home-made index (weights by size) with and without them. Then the last numbers of the simple form."""
from book import *
from final import atleast, episodes, green
from picks import simple
from grid import MOM, QUAL, W as WIDE, TEXT
ew = np.nansum(np.where(M, R, 0), 1) / M.sum(1); PW = np.where(M, CAP, 0); PW = PW / PW.sum(1, keepdims=True)
def idx(mask): w = np.where(mask, PW, 0); w = w / w.sum(1, keepdims=True); h = np.vstack([np.zeros((2, K)), w[:-2]]); return (h * R).sum(1)
base = idx(M); show("home-made index", base, a=2011); show("QQQ", qqq, a=2011); C = {"strength": MOM, "cash earnings": QUAL, "both": rk(MOM) + rk(QUAL), "filings model": WIDE, "all three": rk(MOM) + rk(QUAL) + rk(WIDE)}
for nm, S in C.items():
    for n in (10, 20):
        r = run(-np.where(M, S, np.nan), n, 21, keep=int(1.5 * n), offs=range(0, 21, 4), start=2013).mean(1); a, b = ([25200 * (r - ew)[slice(*span(*q))].mean() for q in ((2013, 2019), (2020, 2026))]); d = (r - ew)[slice(*span(2013, 2026))]; rank = pd.DataFrame(np.where(M, S, np.nan)).rank(axis=1).values; step = np.repeat(np.arange(0, T, 5), 5)[:T]; keep = (rank > n)[step] & M; x = idx(keep) - base; xx = x[slice(*span(2013, 2026))]
        print(f"worst {n} by {nm:14s} against the average member {a:5.1f} and {b:5.1f} points a year, t {d.mean() / d.std() * len(d) ** .5:4.1f} | index without them {25200 * xx.mean():4.1f} a year, t {xx.mean() / xx.std() * len(xx) ** .5:4.1f}", flush=True)
log("avoid list", 10, "worst 10 or 20 by five rankings", "see NOTES")
S3 = atleast(simple(), .03); r, _, _ = trade(S3); print("simple form:", green(r)); e = episodes(S3, .03); c = e[e.closed]; print(f"stays {len(e)}: won {100 * (c.ret > 0).mean():.0f}%, beat QQQ {100 * (c.ret > c.qqq).mean():.0f}%, average {100 * c.ret.mean():.1f}%, QQQ {100 * c.qqq.mean():.1f}%, median {100 * c.ret.median():.1f}%, loser {100 * c.ret[c.ret <= 0].mean():.1f}%, winner {100 * c.ret[c.ret > 0].mean():.1f}%, sessions {c.sessions.mean():.0f}"); m = slice(*span(2014, 2026)); Y = yr[m]; print("simple without 2020 %.1f%%, without 2020 and 2026 %.1f%%" % (100 * ann(r[m][Y != 2020]), 100 * ann(r[m][~np.isin(Y, (2020, 2026))])))
ix = {n: k for k, n in enumerate(NAME.astype(str))}
