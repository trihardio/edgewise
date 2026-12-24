"""How many books are really needed: each month only the N with the most money are kept, at the same total money a place. 2x costs, renewal charged."""
from accounts import *
rows = {}
for nm in ACC:
    S, g = account(nm); c = money(S.columns, g); pl = PL[S.columns]
    for N in (6, 8, 10, 12, 15, 20, 99):
        M = S * c; K = M.where(M.rank(axis=1, ascending=False, method="first") <= N, 0.)
        for p in ("cr", "id", "us"): k = pl[pl == p].index; b, a = K[k].sum(axis=1), M[k].sum(axis=1); K[k] = K[k].mul((a / b.where(b > 0)).fillna(0), axis=0)
        K = K.clip(upper=.35); s = green(run(R2, K / c, g), True); w = (K / c).iloc[-1]; rows[f"{nm}, {N} books"] = {q: s[q] for q in ("yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rm", "years")} | {"FD %": 100 * K["fasth"].iloc[-1], "crash": float(shape(w[w > 0], g)["crash"]), "books 2027": " ".join(K.iloc[-1].sort_values(ascending=False).index[:N]) if N <= 12 else ""}
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e19.csv"); print(t.drop(columns="books 2027").map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string()); print(t["books 2027"][lambda v: v.str.len() > 0].iloc[[2, 3]].to_string())
