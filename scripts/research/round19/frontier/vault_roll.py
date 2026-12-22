"""Rolling proof for vault picking: each year use the ranking that did best in the years before. HLP left out of the choice."""
from vault_pick import *
def chain(src, menu_min, tag):
    V = [v for v in load(src) if v.get("rel", "normal") == "normal"]; I, J, E, K, L = grid(V); FE.clear(); R = {}
    for mine in menu_min:
        for top in (5, 10, 20):
            for k, s in SCORES.items(): R[k, mine, top] = run(V, I, s, top, mine)
    D = pd.DataFrame(R); D.to_parquet(f"data/{tag}_menu.parquet"); y = D.index.year; ann = lambda r: r.mean() / (r.std() + 1e-9)
    out = []
    for yr in (2025, 2026):
        b = D[(y < yr) & (y >= 2024)].apply(ann).idxmax(); out.append(D.loc[y == yr, [b]].iloc[:, 0].rename("r")); print(tag, yr, "picked", b, f"past sh {ann(D[(y < yr) & (y >= 2024)][b]) * 7.2:.2f}; year {((1 + out[-1]).prod() - 1):.1%}")
    r = pd.concat(out); print(tag, "chain", stat(r)); q = (1 + D[y >= 2024]).prod() ** (1 / 2.97) - 1; print(tag, "menu: median cagr", f"{q.median():.1%}", "best", q.idxmax(), f"{q.max():.1%}", "share above 0", (q > 0).mean().round(2)); return r
if __name__ == "__main__": chain("vault_hist.jsonl", (2e4, 1e5), "vault")
