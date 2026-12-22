"""Upgrades: boosted trees beside the linear forecast, swaps judged against the two funds' own costs, liquidity floor. Close fills only."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "ml_crypto/data/pylib"))
import cef_book as K_; from cef_book import *; import lightgbm as lgb
import cef_model as M
def book2(S, K=10, lam=1., kc=1., u=ok, gate=None, ids=False):
    """Swap worst holding j for best candidate i when forecast_i - forecast_j > lam x (cost_i + cost_j). gate = share of the book to keep invested."""
    F_ = S.where(u).to_numpy(); cost = kc * (.0005 + SP / 2); base = .0005 + SP / 2; w = np.zeros(m); out = np.zeros(len(idx)); to = np.zeros(len(idx)); W = []; csh = 1.
    for t in range(K_.s0, len(idx) - 1):
        f = np.where(np.isfinite(F_[t]), F_[t], -9); net = np.where(w > 0, f + lam * base[t], f - lam * base[t]); order = np.argsort(-net); tgt = [j for j in order[:K] if f[j] > -9]; held = np.where(w > 0)[0]; sell = [j for j in held if j not in tgt]; buy = [j for j in tgt if w[j] == 0]
        e = t + 1; v0 = w.sum() + csh; w = w * (1 + Rr[e]); csh += (w[sell] * (1 - cost[t, sell])).sum(); to[e] = w[sell].sum() / v0; w[sell] = 0
        if buy: slot = csh / len(buy); w[buy] += slot * (1 - cost[t, buy]); csh = 0.
        out[e] = (w.sum() + csh) / v0 - 1
        if ids: W.append((idx[e], w / (w.sum() + csh)))
    x = pd.Series(out, idx).iloc[K_.s0 + 1:]; return (x, to, W) if ids else (x, to[K_.s0:].mean() * 252)
if __name__ == "__main__":
    f = yh.H / "cef_lgb.pkl"
    if not f.exists():
        cap = {}; src = open(M.__file__).read().split('if __name__ == "__main__":')[1]; body = "\n".join(l[4:] for l in src.splitlines() if l.strip()); body = body.split("for y in range(2003, 2027):")[0]; g = dict(vars(M)); exec(body, g); L, feat, d = g["L"], g["feat"], g["d"]; P = {}
        for t in ("C5", "C10"):
            o = pd.Series(np.nan, L.index)
            for y in range(2003, 2027):
                te = d.year == y; tr = (d < pd.Timestamp(y, 1, 1) - pd.Timedelta(days=20)) & L[t].notna().to_numpy() & (d.dayofweek.isin([1, 3]))
                b = lgb.train(dict(objective="regression", learning_rate=.04, num_leaves=15, min_data_in_leaf=300, feature_fraction=.4, bagging_fraction=.6, bagging_freq=1, lambda_l2=10, max_bin=63, num_threads=2, verbose=-1), lgb.Dataset(L.loc[tr, feat], L.loc[tr, t].clip(-.08, .08)), 250); o[te] = b.predict(L.loc[te, feat])
            P[t] = o.unstack().reindex(index=idx, columns=C.columns)
        pd.to_pickle(P, f)
    T = pd.read_pickle(f); S = {"lin5": PR["C5"], "lin10": PR["C10"], "lgb5": T["C5"], "lgb10": T["C10"], "mix": (PR["C5"] + PR["C10"] + T["C5"] + T["C10"]) / 4 * 1.2}; R_ = {}
    for n, s in S.items():
        for K in (5, 10, 20):
            for lam in (1., 1.5, 2., 3.):
                x, tn = book2(s, K, lam); R_[(n, K, lam)] = x; a = stat(x["2006":]); b = stat(x["2016":]); c = stat(x["2023":])
                if lam in (1.5, 2.) : print(f"{n:6} K{K:2} lam{lam} turn {tn:4.0f}x | 06on {a[1]:5.1f}% sr {a[0]:.2f} dd {a[2]:.0f} | 16on {b[1]:5.1f}% sr {b[0]:.2f} | 23on {c[1]:5.1f}% sr {c[0]:.2f}")
    pd.DataFrame(R_).to_pickle(yh.H / "cef_up.pkl")
