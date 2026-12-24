"""Yearly choice from the past: the Hyperliquid pair on its own (from June 2023), and every mix of the six facts (from November 2023)."""
import itertools
from j1 import *
def roll(R, R2, nm, save=None):
    ix_ = R.index; S = R.apply(lambda c: st(c)["sh"]); print(f"{nm}: versions {R.shape[1]}, positive {100*(R.mean()>0).mean():.0f}%, median Sharpe {S.median():.2f}"); log([[nm, k, round(st(R[k])["cagr"], 1), round(v, 2), "", "", ""] for k, v in S.items()])
    rep(R.mean(axis=1), "  average of all versions"); rep(R2.mean(axis=1), "    2x costs")
    for top in (1, 10, 30):
        c, c2 = [], []
        for y in (2024, 2025, 2026): p = R[ix_.year < y].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; c.append(R[ix_.year == y][p].mean(axis=1)); c2.append(R2[ix_.year == y][p].mean(axis=1)); print("    ", y, list(p[:2])) if top == 10 else 0
        r = pd.concat(c); rep(r, f"  yearly choice, best {top}"); rep(pd.concat(c2), "    2x costs")
        if save and top == 30: r.rename("ret").rename_axis("date").to_csv(HERE / save)
if __name__ == "__main__":
    Q = full; mq = Q.idx >= pd.Timestamp("2023-06-01"); R, R2 = {}, {}
    for un, u in {"100": Q.uni(100), "200": Q.uni(200), "150nm": Q.uni(150, memes=False)}.items():
        for w in (14, 30, 60):
            a, b = Q.fact(lg(s_(q, w)) - lg(s_(bq, w))), Q.fact(lg(s_(q, w)) - lg(s_(n_, w))); ok_ = u & ~np.isnan(a); za, zb = np.nan_to_num(z(a, u)), np.nan_to_num(z(b, u))
            for fn, F in (("share", za), ("size", zb), ("both", za + zb)):
                for how in ("fifth", "rank"):
                    for H_ in (7, 14, 28): n1, g, _ = book(Q, sleeves(np.where(ok_, F, np.nan), u, H_, how)); k = f"{fn}{w}|{un}|{how}|{H_}"; R[k] = n1[mq]; R2[k] = (2 * n1 - g)[mq]
    roll(pd.DataFrame(R, Q.idx[mq]), pd.DataFrame(R2, Q.idx[mq]), "hyperliquid_pair", "returns_hyperliquid_share.csv")
    R, R2 = {}, {}
    for k in range(1, 7):
        for ks in itertools.combinations(X, k):
            F = np.where(ok, sum(X[c] for c in ks), np.nan)
            for how, H_ in (("fifth", 7), ("fifth", 14), ("rank", 14), ("fifth", 28)): n1, g, _ = book(P, sleeves(F, U, H_, how)); c = f"{'+'.join(ks)}|{how}|{H_}"; R[c] = n1[m]; R2[c] = (2 * n1 - g)[m]
    roll(pd.DataFrame(R, ix), pd.DataFrame(R2, ix), "six_facts", "returns_crowd_map.csv")
