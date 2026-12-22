"""Closed-end fund panel: price, NAV, discount, next-day returns. Funds alive on 2026-12-22 (dead funds have no free NAV)."""
import numpy as np, pandas as pd, yh, warnings; warnings.filterwarnings("ignore")
def panel(start="1999-01-01"):
    f = yh.H / "cef_panel.pkl"
    if f.exists(): return pd.read_pickle(f)
    X = {k: {} for k in ("C", "O", "A", "N", "NA", "V", "D")}
    for p in sorted((yh.H / "cef").glob("*.parquet")):
        s = p.stem; n = yh.H / "cefnav" / f"X{s}X.parquet"
        if not n.exists(): continue
        d, n = pd.read_parquet(p), pd.read_parquet(n); j = d.index.intersection(n.index)
        if len(j) < 250: continue
        q = (d.close / n.close).reindex(j)                       # reverse splits: Yahoo rescales the old prices, not the old NAVs
        for t in q.index[45:-3]:
            a, b = q[:t].iloc[-46:-1].median(), q[t:].iloc[:20].median(); k = round(a / b) if b > 0 else 1
            if k >= 2 and a > 1.5 and abs(a / b / k - 1) < .12 and q[t] < .7 * q[:t].iloc[-2]: n.loc[n.index < t, ["close", "adj"]] *= k; print("split", s, t.date(), k); break
        q = (d.close / n.close).reindex(j); c = np.corrcoef(d.adj.reindex(j).pct_change(21).fillna(0).clip(-.5, .5), n.adj.reindex(j).pct_change(21).fillna(0).clip(-.5, .5))[0, 1]
        if not (.5 < q.median() < 1.6) or c < .35: print("drop", s, round(q.median(), 2), round(c, 2)); continue
        for k, v in dict(C=d.close, O=d.open, A=d.adj, V=d.volume, D=d["div"], N=n.close, NA=n.adj).items(): X[k][s] = v[v.index >= start]
    X = {k: pd.DataFrame(v).sort_index() for k, v in X.items()}; ix = X["C"].index[X["C"].notna().sum(axis=1) > 5]; X = {k: v.reindex(ix) for k, v in X.items()}
    pd.to_pickle(X, f); return X
if __name__ == "__main__":
    X = panel(); C, N = X["C"], X["N"]; d = C / N - 1; print(C.shape); print("funds with price and NAV:", (C.notna() & N.notna()).sum(axis=1).groupby(C.index.year).median().astype(int).to_dict())
    print("median discount", (100 * d.median(axis=1)).groupby(C.index.year).median().round(1).to_dict()); print("daily |ret|>25%", int((X["A"].pct_change(fill_method=None).abs() > .25).sum().sum()), "nav jumps>25%", int((N.pct_change(fill_method=None).abs() > .25).sum().sum()), "stale nav share", (N.diff() == 0).groupby(C.index.year).mean().mean(axis=1).round(2).to_dict())
