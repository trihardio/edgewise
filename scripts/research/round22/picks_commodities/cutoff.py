"""Does a position in 2015 change when everything after 2015 is taken away? And with everything after June 2024 taken away?"""
from west3 import *
if __name__ == "__main__":
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); m, px, r0, k, s = panel3()
    for end in ("2015-12-31", "2024-06-28"):
        yr = int(end[:4]); choose.__defaults__ = (1995, 4, 1/3, None, None, yr); a, b, c, d = (x[:end] for x in (px, r0, k, s)); co = tuple(x[:end] for x in cost); ix = a.index
        P = pool(signals(a, b, c, d), b, co, "all") | pool(signals(a, b, c, d), b, co, "group") | pool(own(a, b, c), b, co, "own") | pool(stocks(ix), b, co, "own"); q, _ = mix(P, b, co); t = q.loc[str(yr)]; g = (t - w.loc[t.index].astype(float)).abs(); print(end, "largest difference in any weight that year", float(g.max().max()), "average size", round(float(w.loc[str(yr)].abs().sum(axis=1).mean()), 2), "last day differing", str(g.max(axis=1)[g.max(axis=1) > 1e-4].index.max())[:10])
