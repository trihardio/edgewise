"""Yearly refitted scores for a report: ridge on the ranked facts, label = 40-session return over liquid stocks. Each year uses only reports whose
label had ended by 1 January. Adds s_ridge_f (report facts only), s_ridge_all (plus price facts) to data/model.parquet, and rank IC by year."""
import sys, warnings
import numpy as np, pandas as pd
import book as B
from facts_map import FEAT, prank
warnings.filterwarnings("ignore")
PRICE = "m20 m60 up200 hi rsm r5 m252 vol60 v20 mcap d_late hour".split(); FUND = [c for c in FEAT if c not in PRICE + ["gap", "d1", "late"]]


def ridge(X, y, Z, lam): m = X.mean(0); G = (X - m).T @ (X - m) + lam * np.eye(X.shape[1]); return (Z - m) @ np.linalg.solve(G, (X - m).T @ (y - y.mean()))


def main(first=2021):
    e = B.events().reset_index(drop=True); idx = B.IDX; y = e.x40.clip(-.5, 1.); done = idx.to_numpy()[np.minimum(e.t.to_numpy() + 41, len(idx) - 1)]; wk = e.time.dt.strftime("%G%V")
    y = y.groupby(wk).rank(pct=True) - .5                                                    # rank within the filing week: the market's own weeks do not teach it
    for n, F in (("ridge_f", FUND), ("ridge_all", FUND + PRICE)):
        X = e[["r_" + c for c in F]].astype(float).fillna(.5).to_numpy() - .5; p = np.full(len(e), np.nan)
        for Y in range(first, 2027):
            tr = (done < np.datetime64(f"{Y}-01-01")) & y.notna().to_numpy() & e.r_g_np.notna().to_numpy(); te = (e.time.dt.year == Y).to_numpy()
            if tr.sum() < 300 or not te.any(): continue
            p[te] = ridge(X[tr], y.to_numpy()[tr], X[te], 100.)
        e["s_" + n] = np.where(e.r_g_np.notna(), p, np.nan)
    M = ["s_ridge_f", "s_ridge_all"]
    e = prank(e, M); e.to_parquet(B.D / "model.parquet")
    for m in M:
        ic = {Y: round(g[m].corr(g.x40, method="spearman"), 3) for Y, g in e[e[m].notna()].groupby(e.time.dt.year)}; g = e[e["r_" + m] > .8]; print(m, "rank correlation with the next 40 sessions", ic, "top fifth x20/40/60", [round(100 * g[f"x{h}"].clip(-.6, 1.5).mean(), 2) for h in (20, 40, 60)], len(g))


if __name__ == "__main__": main()
