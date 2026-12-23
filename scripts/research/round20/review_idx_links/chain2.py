"""Chain again with the lab's own choice rule (plain mean of trades per review, at least 8 reviews) on my trades, for three histories, and with orders
sized before the close is known (names later found locked count in N)."""
import numpy as np, pandas as pd, pathlib
import rebuild as R
ME = pathlib.Path(__file__).resolve().parent; T, _, S = pd.read_pickle(ME / "grid.pkl"); LIVE = ("ok", "limit up")


def book(t, eq0=100e6, cap=.34, part=.05):
    rows = []; eq = eq0; t = t[t.why.isin(LIVE)]
    for day, g in t.groupby("buy"):
        w = min(cap, 1 / len(g)); g = g[g.why == "ok"]; pnl = used = 0
        for x in g.itertuples(): m = np.floor(min(w * eq0, part * x.adv) / (x.cb * 100)) * 100 * x.cb; used += m; pnl += m * x.ret
        rows.append(dict(buy=day, sell=g.sell.max() if len(g) else day, n=len(g), used=used / eq0, ret=pnl / eq0, m=g.ret.mean()))
    return pd.DataFrame(rows)


def tv(b, y, y0, col, least):
    x = b[(b.buy >= y0) & (b.sell < f"{y}")][col].dropna(); return x.mean() / x.std() * len(x) ** .5 if len(x) >= least else -9


B = {k: book(t) for k, t in T.items()}
if __name__ == "__main__":
    pd.to_pickle(B, ME / "books.pkl")
    for nm, y0, col, least in (("2007-, lab's t", "2007", "m", 8), ("2010-, lab's t", "2010", "m", 8), ("2015-, lab's t", "2015", "m", 3), ("2007-, account t", "2007", "ret", 8), ("2010-, account t", "2010", "ret", 8), ("2015-, account t", "2015", "ret", 3)):
        pk = {}; c = []
        for y in range(2015 if y0 != "2015" else 2016, 2028):
            s = {k: tv(b, y, y0, col, least) for k, b in B.items()}; k = max(s, key=s.get); pk[y] = f"{'std' if k[0] else 'all'} {k[1]:.0f} h{k[2]} ({s[k]:.1f})"; c.append(B[k][B[k].buy.dt.year == y])
        c = pd.concat(c); g = (1 + c.ret).groupby(c.buy.dt.year).prod() - 1; n = 12 if y0 != "2015" else 11
        print(nm, pk); print("   ", (g * 100).round(1).to_dict(), "CAGR", round(((1 + c.ret).prod() ** (1 / n) - 1) * 100, 2), "t", round(c.ret.mean() / c.ret.std() * len(c) ** .5, 2), "n", len(c))
    b = B[False, 20.0, 1]; b = b[b.buy >= "2015"]; print("fixed rule", R.stats(b, S)[0])
