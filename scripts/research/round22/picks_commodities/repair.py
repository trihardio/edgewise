"""Round 21's Grain Flow on honest prices after March 2024, and what the West mix adds to books that exist."""
from final import *
from west3 import panel3, repaired, FUND, funds
if __name__ == "__main__":
    q = pd.read_parquet(RS / "round21/physical_weekly/data/book_w.parquet"); print("weights file", q.shape, list(q.columns)[:12], str(q.index[-1])[:10])
    R0 = pd.read_parquet(RS / "round20/review_macro_new/data/fut.parquet"); old = pd.read_csv(RS / "round21/physical_weekly/returns_grain_flow.csv", index_col=0, parse_dates=True).iloc[:, 0]; m, px, r, k, s = panel3(); ix = r.index; cost = costs(m, ix, C); c = [x for x in q.columns if x in C]; W = q[c].reindex(ix).fillna(0); f, _ = funds()
    A = r.copy(); rep_ = r.copy()
    for x in c: rep_.loc["2024-04-01":, x] = repaired(x, ix)[0].fillna(0)["2024-04-01":]
    for a, b in (("2024-04", "2024-12"), ("2025", "2025"), ("2026", "2026"), ("2025-07-15", "2026-12-24"), ("2024-04", "2026-12-24")):
        g = lambda y: round(100 * float((1 + y[a:b].dropna()).prod() - 1), 1); print(f"{a} to {b}: as handed in {g(old)}%, same weights on the old prices {g(run(W, R0.reindex(ix)[c], cost))}%, on fund prices {g(run(W, A, cost))}%, on repaired fronts {g(run(W, rep_, cost))}%")
    for x in c: o, n = (1 + R0[x]["2024-04":].fillna(0)).prod() - 1, (1 + rep_[x]["2024-04":].fillna(0)).prod() - 1; print(f"  {x}: hold since April 2024, old prices {100 * o:.0f}%, repaired front {100 * n:.0f}%" + (f", fund {100 * ((1 + A[x]['2024-04':].fillna(0)).prod() - 1):.0f}%" if x in FUND else ""))
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); y = live(run(w, r, cost, 1)); X = {"trend and carry (19)": "round19/macro/returns_trend_carry_1x.csv", "grain flow (21)": "round21/physical_weekly/returns_grain_flow.csv", "physical book (20)": "round20/macro_new/returns_physical_book.csv"}
    Z_ = pd.concat({k: pd.read_csv(RS / p, index_col=0, parse_dates=True).iloc[:, 0] for k, p in X.items()} | {"y": y}, axis=1); Z_.index = Z_.index.normalize()
    for cols in ([list(X)[0]], [list(X)[1]], [list(X)[2]], list(X)):
        for st in ("2000", "2016"):
            d = Z_[["y"] + cols][st:].dropna(); G = np.column_stack([np.ones(len(d))] + [d[c] for c in cols]); b, *_ = np.linalg.lstsq(G, d.y.to_numpy(), rcond=None); e = d.y - G @ b; se = np.sqrt(np.linalg.inv(G.T @ G)[0, 0] * e.var()); print(f"West mix from {st} against {', '.join(cols)}: left over {252 * 100 * b[0]:.1f}% a year, t {b[0] / se:.1f}, slopes {np.round(b[1:], 2)}")
