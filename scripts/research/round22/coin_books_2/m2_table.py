"""What each of the eleven perp books earns when all of them pay one memecoin cost: 1% a side, and next to it the cost measured on the order book on 24 December 2026 (m1_depth.py).
Trades and returns are round 21's (one_account): the returns already carry the cost each book was tested with, so only the difference is charged."""
from sim import *
sys.path.insert(0, str(RR / "round21/one_account")); import engine as E
c0 = E.SIDE; c1 = sides(E.SY); X = pd.read_parquet(ME / "data/depth_now.parquet").set_index("coin"); g = X.groupby("meme").c5000.median(); mm = c1 > .01
c2 = np.where(mm, 5e-4 + np.maximum(np.nan_to_num(X.c5000.reindex(E.SY).to_numpy(float), nan=X[X.meme].c5000.quantile(.9)), 2e-4), c0); print("memecoins", int(mm.sum()), "median cost of 5,000 dollars, bps a side:", (g * 1e4).round(1).to_dict())
own = {"listing", "unlock"}; rows = []
for b in E.PERP:
    q = np.abs(E.trades(b)[0]); r = E.ret(b); m = r.notna(); day = lambda c: pd.Series((q @ c).reshape(E.ND, 6).sum(1), E.DAYS)
    a0, a1, a2 = day(c0), day(c1), day(c2); base = a1 if b in own else a0; sh = pd.Series((q @ mm.astype(float)).reshape(E.ND, 6).sum(1), E.DAYS)[m].sum() / q.sum()
    o = dict(book=b, start=str(r[m].index[0].date()), meme_share=100 * sh)
    for nm, a, k in (("as tested", base, 1), ("1%", a1, 1), ("measured", a2, 1), ("1%, 2x all costs", a1, 2)): s = st((r - (k * a - base))[m]); o |= {nm: s["cagr"], nm + " sr": s["sr"], nm + " dd": s["dd"]}
    y = (r - (a1 - base))[m]; o["years at 1%"] = yr(y); rows.append(o)
T = pd.DataFrame(rows).set_index("book"); T.to_csv(ME / "data/m2_table.csv"); print(T.drop(columns="years at 1%").round(2).T.to_string()); print(T["years at 1%"].to_string())
