"""The paper book Weekend Snapback, unchanged but for its exits: the best three of eleven exit hours on earlier weekends only."""
from t29_compare import *
if __name__ == "__main__":
    A = All(); b = old(A).r; Z = pd.DataFrame({q: old(A, exits=(q,)).r for q in (47, 48, 49, 50, 51, 52, 54, 57, 60, 62, 68)}).fillna(0); o, C = {}, {}
    for i in range(6, len(Z)): p = Z.iloc[:i]; c = (p.mean() / p.std()).fillna(-9).nlargest(3).index; o[Z.index[i]] = Z.iloc[i][c].mean(); C[Z.index[i]] = tuple(x - 48 for x in c)
    o = pd.Series(o); bb = b.reindex(o.index); f = old(A, exits=(49, 51, 52)).r; line("paper book", bb); line("ROLLING: best 3 exits of earlier weekends", o); cmp("", o, bb); ff = f.reindex(o.index); line("fixed: Monday 01, 03, 04 UTC", ff); cmp("", ff, bb)
    rng = np.random.default_rng(2); d = eq(ff, bb) - bb; z = []
    for _ in range(3000): c = rng.choice(Z.columns, 3, replace=False); r = Z.loc[o.index, c].mean(axis=1); z.append(r.mean() / r.std() * 52 ** .5)
    print("3,000 random sets of three exits: Sharpe mean", np.mean(z).round(2), "| as good as rolling", f"{np.mean(np.array(z) >= o.mean()/o.std()*52**.5):.0%}", "| as good as the fixed set", f"{np.mean(np.array(z) >= ff.mean()/ff.std()*52**.5):.0%}"); print("choices (Monday hour UTC)", {str(k.date()): v for k, v in list(C.items())[::8]})
    print("by month %", {str(k): round(v * 100, 1) for k, v in o.groupby(o.index.to_period("M")).sum().items()}); w2 = 2 * COST; print("net of 0.40% a side:", end=" "); g = pd.DataFrame({q: old(A, exits=(q,)).gross for q in (49, 51, 52)}).mean(axis=1).reindex(o.index); line("rolling, 0.40% a side", o - 2 * g * COST)
    dd = pd.date_range(o.index[0], "2026-12-21"); o.reindex(dd).fillna(0).rename("ret").rename_axis("date").to_csv(W / "returns_weekend_snapback_paper_new_exits.csv")
