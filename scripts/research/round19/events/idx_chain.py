"""Rolling proof. Each year the versions of P (from 2023-07) and H (from 2020-07) are picked on earlier years only, by Sharpe; the book of that year is the chosen pair plus S.
2021-2023 can only trade H. Also: the average of ALL versions (no picking), and the stress tests."""
from idx_book import *
pg = list(itertools.product((None, 0., .05), (False, True), (40, 60, 90), (.25, 9.))); hg = list(DH); sl = (7, 10, 20)
RP = {p: book(events(P=p, S=False, H=None), 10, start="2023-07-20")[0] for p in pg}; RH = {h: book(events(P=None, S=False, H=(*h, False)), 10, start="2020-07-01")[0] for h in hg}
sh = lambda r: r.mean() / (r.std() + 1e-9); pick = lambda R, y: max(R, key=lambda k: sh(R[k][R[k].index.year < y]))
def chain(**kw):
    parts = []; log = {}
    for y in range(2021, 2027):
        h = pick(RH, y); p = pick(RP, y) if y >= 2024 else None; B = {n: book(events(P=p, S=y >= 2024, H=(*h, False)), n, start="2020-07-01", **kw)[0] for n in sl}
        n = max(sl, key=lambda n: sh(B[n][B[n].index.year < y])) if y >= 2024 else 10; parts.append(B[n][B[n].index.year == y]); log[y] = (p, h, n)
    return pd.concat(parts), log
if __name__ == "__main__":
    f = lambda n, r: print(f"{n:34s}", {k: (float(v) if not isinstance(v, dict) else {a: float(b) for a, b in v.items()}) for k, v in ix.stat(r).items()})
    c, log = chain(); print(log); f("CHAIN 2021-26", c); f("CHAIN 2024-26", c[c.index >= "2024"]); f("  without 2025", c[(c.index >= "2024") & (c.index.year != 2025)]); c2, _ = chain(cost=2.); f("CHAIN 2x cost 2024-26", c2[c2.index >= "2024"]); f("  without 2025", c2[(c2.index >= "2024") & (c2.index.year != 2025)])
    for d in (1, 3): c3, _ = chain(late=d); f(f"CHAIN bought {d} sessions later 24-26", c3[c3.index >= "2024"])
    c4, _ = chain(equity0=1e9); f("CHAIN Rp 1bn account 24-26", c4[c4.index >= "2024"])
    c.rename("ret").rename_axis("date").to_csv(ix.H / "out/chain_idx.csv")
    al = [book(events(P=p, S=True, H=(*h, False)), 20, start="2024-01-02")[0] for p in pg[::1] for h in hg[:1]]; s = [ix.stat(r) for r in al]; print("all", len(al), "P versions + S + H, from 2024: cagr min %.1f median %.1f max %.1f; sharpe min %.2f median %.2f; 2024 min %.1f median %.1f; 2026 min %.1f median %.1f" % (min(z["cagr"] for z in s), np.median([z["cagr"] for z in s]), max(z["cagr"] for z in s), min(z["sharpe"] for z in s), np.median([z["sharpe"] for z in s]), min(z["years"][2024] for z in s), np.median([z["years"][2024] for z in s]), min(z["years"][2026] for z in s), np.median([z["years"][2026] for z in s])))
    avg = pd.concat(al, axis=1).mean(axis=1); f("average of all versions", avg)
